# Architecture atlas

Visual reference diagrams for the MLA-C02 handbook. These are conceptual schematics, not deployed infrastructure. Service glyphs are custom illustrations, not official AWS architecture icons.

## Day 01 · Data preparation

### 01 · SageMaker training input modes
![Input modes](day-01/sagemaker-training-input-modes.svg)

### 02 · Streaming feature preparation
![Streaming feature preparation](day-01/streaming-feature-preparation.svg)

### 03 · Leakage-safe target encoding
![Target encoding](day-01/leakage-safe-target-encoding.svg)

[Back to Day 01 notes](../daily-learning/day-01.md) · [Home](../README.md)

## Visual conventions

- Green: storage; orange: processing; purple: stream and transformation; teal: ML compute; blue: data preparation; red: exception or held-out boundary.
- Solid arrows: primary data or artifact flow. Dashed arrows: secondary or exception paths, labeled in the diagram or caption.
- Icons are illustrative; SVG source files are editable and version controlled. Mermaid source is retained alongside the original two workflows in the study notes.
