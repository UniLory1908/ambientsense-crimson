# From replay to the room

Source of requirements — AmbientSense project brief, sections 2–9, Teams. Keep course PDFs and student identifiers out of the public tree.

## Bench decisions

Use one fixed table. Point the ultrasonic beam along the approach path at a stable background within range. Offset the PIR slightly to catch lateral movement. Mount the MPU-6050 rigidly on the keyboard table. Keep the microphone nearby and aim the light sensor at a controllable lamp. Record dimensions, beam direction and empty distance in a measured room diagram. The virtual pin in config is provisional. Document actual wiring, including the divider required on HC-SR04 Echo by section 2.

1. Test B5 first. Capture synchronized peaks for real typing, light knocks, dragging and recorded sound. Compare distributions before choosing thresholds. If typing is too weak, evaluate B4 (vibrating phone, Medium) on the same table.
2. Test D1 with approach only, knock only, reversed order, an object moving without PIR motion and approach followed by typing. Tune the approach window and knock deadline independently. Prefer D1 for the live demo if repeatable.
3. Test C5 in a controlled empty room. Measure PIR reset time and the background range. A quiet PIR and a clear beam cannot exclude a stationary person outside the monitored area. Document the blind zones and test with bystanders. Record C5 in a suitable room if the seminar audience prevents a clean demonstration.

## Integration checklist

| Brief | Offline baseline | Remaining work |
| --- | --- | --- |
| R1–R2 | CSV input, shared relative time, invalid range handling | Pi acquisition at device rates, common monotonic timestamps, gravity removal, audio normalization, peak pairing, debounce, freshness and sensor health |
| R3 | Three independent stateful rules | Calibrate on recorded traces, validate on separate trials and check cross-triggering |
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
