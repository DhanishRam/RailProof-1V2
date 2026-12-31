# RailProof 1V2 · Altium gallery

[Overview](../README.md) · [Walkthrough](Walkthrough.md) · [Schematic PDF](../Design/R5/Outputs/Schematic%20Prints.PDF) · [Editable CAD](../Design/R5/)

Five Altium Designer 26.12.2 screenshots and two detail crops. Open any image at full resolution. The local R5 editor supplied these views. The published CAD and results use the frozen release. The local PCB file differs in binary content from that archive.

## Assembly

J1 supplies the converter at left. J3 serves the quiet load above J2, the pulsed load. White bodies show component envelopes.

[![Assembly in Altium Designer](altium/R5/R5-01-Assembly.png)](altium/R5/R5-01-Assembly.png)

## Converter in perspective

The four local bypass parts sit between U1 and the two larger input ceramics. The large square body beside U1 is the 680 nH inductor.

[![Converter in perspective in Altium Designer](altium/R5/R5-02-Converter.png)](altium/R5/R5-02-Converter.png)

## Split feeds

Follow the red copper from the bank. The lower feed is three times wider than the upper feed. Both belong to 1V2_ROOT.

[![Split feeds in Altium Designer](altium/R5/R5-03-Routing.png)](altium/R5/R5-03-Routing.png)

## Power conversion

Trace the input, switching stage and feedback. R4 and R5 here are resistor references.

[![Power conversion in Altium Designer](altium/R5/R5-04-Power.png)](altium/R5/R5-04-Power.png)

## Load distribution

Compare C12 and C15 at A with C13 and C14 at B. The actual test currents live in the simulator.

[![Load distribution in Altium Designer](altium/R5/R5-05-Distribution.png)](altium/R5/R5-05-Distribution.png)

## Input copper detail

The local returns above U1 help limit input overshoot. Shared inductance remains a major uncertainty.

[![Input copper detail in Altium Designer](altium/R5/R5-06-PVIN.png)](altium/R5/R5-06-PVIN.png)

## Load contacts detail

C14 sits next to J3 and C15 next to J2. The smaller pads provide adjacent probe returns.

[![Load contacts detail in Altium Designer](altium/R5/R5-07-Ports.png)](altium/R5/R5-07-Ports.png)
