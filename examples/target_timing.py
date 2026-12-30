"""Audit one saved four-target PsychoPy profile without starting the launcher."""

import argparse
import json
import math
from decimal import Decimal
from pathlib import Path

import sstim
from rdflib import DCTERMS, Literal, RDF, RDFS


def positive(value):
    return type(value) in (float, int) and math.isfinite(value) and value > 0


def describe(profile, base):
    refresh = profile["refresh_hz"]
    targets = profile["targets"]
    if not positive(refresh) or not isinstance(targets, list) or len(targets) != 4:
        raise ValueError("Expected a positive refresh_hz and four targets")

    layout = sstim.Stimulus(base, label="Configured PsychoPy flicker during active cues")
    timing = {}
    references = set()
    for target in targets:
        name = target["id"]
        period, bright = target["period_frames"], target["bright_frames"]
        if not isinstance(name, str) or not name.strip() or name in timing:
            raise ValueError("Target IDs must be nonempty and distinct")
        if type(period) is not int or type(bright) is not int or not 0 < bright < period:
            raise ValueError(f"{name}: expected 0 < bright_frames < period_frames")

        # stimulus.bright_at uses frame counts even when config.reference_frequency
        # selects an explicit frequency for the decoder.
        hz = refresh / period
        reference = target.get("reference_hz")
        if reference is None:
            reference = hz
        if not positive(reference) or reference in references:
            raise ValueError(f"{name}: invalid or duplicate decoder reference")
        references.add(reference)
        timing[name] = (bright, period, hz, reference)
        layout.channel(name, signal=layout.signal(hz=hz, shape="square"),
                       modality="visual", medium="visual-light", placement="eyes",
                       parameter="luminance", mechanism="direct-presentation")

    graph = layout.graph()
    expand = graph.namespace_manager.expand_curie
    for channel in graph.subjects(RDF.type, expand("sstim-ex:StimulusChannel")):
        name = str(graph.value(channel, RDFS.label))
        bright, period, _, reference = timing[name]
        graph.add((channel, expand("sstim-ex:hasDutyCycle"), Literal(Decimal(bright) / period)))
        graph.add((channel, DCTERMS.description, Literal(
            f"{bright} bright frames per {period} at {refresh} Hz. Decoder reference {reference:g} Hz."
        )))
    return graph, timing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--base", required=True, help="Unique profile URL ending in / or #")
    args = parser.parse_args()
    try:
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
        graph, timing = describe(profile, args.base)
        report = sstim.validate(graph, profile="full", version="0.22.0")
        if not report.ok:
            parser.error(str(report))
        turtle = graph.serialize(format="turtle")
        with args.output.open("x", encoding="utf-8") as file:
            file.write(turtle)
    except (OSError, KeyError, TypeError, ValueError, OverflowError, sstim.SstimError) as error:
        parser.error(str(error))

    print("target\tbright/period\tplanned Hz\tdecoder Hz")
    for name, (bright, period, hz, reference) in timing.items():
        print(f"{name}\t{bright}/{period}\t{hz:.6f}\t{reference:.6f}")


if __name__ == "__main__":
    main()
