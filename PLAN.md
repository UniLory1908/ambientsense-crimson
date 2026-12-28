# From replay to the room

Source of requirements — AmbientSense project brief, sections 2–9, Teams. Keep course PDFs and student identifiers out of the public tree.

## Team decisions

CRIMSON selected D1, D2 and C5. See the [event assignments](README.md#selected-events). Each owner designs the rule, chooses parameters, writes tests and prepares evidence for that event.

Use a single station layout for all three events. Document the table mounting, room dimensions, clear ultrasonic range, PIR coverage and lamp position. Include the HC-SR04 Echo voltage divider specified in the brief.

During integration, check D1 and D2 on the same recordings to identify false triggers. For C5, document what the sensors can observe in the room and check for stationary occupants and missing readings. Agree on the live demo after hardware trials.

## Integration checklist

| Brief | Offline baseline | Remaining work |
| --- | --- | --- |
| R1–R2 | [D1 drivers and raw sensor mocks](docs/acquisition.md), feature replay, gravity removal and peak normalization | Verify live timing, latency and wiring, add light input, coordinate shared sampling and report sensor health |
| R3 | [D1 offline detector](docs/d1.md) and D2/C5 templates | Implement D2 and C5, calibrate all three on recorded traces, validate on separate trials and check cross-triggering |
| R4 | Append-only JSON Lines with decision frame | Add wall clock, stable event IDs and evidence from the whole window |
| R5 | Pending | Send JSON events and health asynchronously over HTTP or MQTT. Persist unsent items, retry after reconnect and check duplicates. PC dashboard displays health and chronological events only |
| R6 | Console OLED spy | SSD1306 128×64 with timed labels and event time |
| R7 | Single JSON configuration for replay | Extend with real acquisition, network and display settings. Freeze demo configuration |

Keep acquisition, fusion, logging, transport and local display on the Pi. Keep the dashboard separate. Replace the replay input and display in the entry point when integrating hardware. Never silently fall back to simulated readings in a live demo.

## Submission checklist · 20 January 2027

- Test the projector and system in the assigned slot between 09:30 and 13:30 in Aula Seminari, F4. Complete submission before 15:00.
- Public repository with all modules, demo settings, installation and startup, measured layout, wiring, tuning data, slide source and PDF, and videos or links.
- One continuous video per event including the live one, up to 60 seconds each. Show stimulus and notification together, two successful repetitions and one rejected single-sensor stimulus. Show elapsed time and speed factor if accelerated.
- Present title and team, events and sensors, layout, one fusion slide per event and videos after the corresponding non-live slides. End with limits and next steps. Allow 10 minutes for slides, 5 for live positive and negative cases, 5 for questions.
- Submit the [group form](https://forms.gle/286181JecWARgS9g9) once. Upload the CycloneDX BOM separately via [bomcheck](https://sabato-nocera.github.io/bomcheck/). Keep it outside Git. Only institutional Microsoft Copilot is permitted for LLM assistance with BOM creation and finalization.
