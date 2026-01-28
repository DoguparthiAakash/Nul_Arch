# PCB Layout Guide

You are now in the Physical World. The Schematic was the "Plan", this is the "City".

## 1. Placement (The Strategy)
Arrange your parts logically to minimize wire length.

1.  **Connector (J1)**: Place this on the **Left Edge** of the black area. This is where the cable plugs in.
2.  **Regulator (U1)**: Place this close to the Connector.
3.  **CPU (U2)**: Place this massive chip in the **Center**.

## 2. Routing (The Wiring)
Now we connect the copper traces.

1.  **Select Tool**: Click the **Route Tracks** icon (Right toolbar, looks like a green wire angle) or press **'X'**.
2.  **Power Trace (5V)**:
    *   Click `J1 Pin 1`.
    *   Draw a line to `U1 Pin VI`.
    *   *Tip*: Make this line thick if you can, but default is fine for now.
3.  **Core Power Trace (1.5V)**:
    *   Click `U1 Pin VO`.
    *   Draw a line to `U2 Pin P1` (One of the top pins on the CPU).
4.  **Ground Plane (The Easy Way)**:
    *   Instead of wiring all GNDs, we usually pour a plane.
    *   For now, just wire `J1 Pin 2` -> `U1 GND` -> `U2 VSS`.

## 3. Visualization
*   Press **Alt + 3** to see the 3D View of your motherboard!
