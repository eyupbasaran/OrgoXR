# OrgoXR

Mixed reality for learning organic reaction mechanisms — Koç University, COMP 491 Computer Engineering Design, Fall 2026.

OrgoXR is a seated, passthrough mixed-reality app for Meta Quest 3, with a desktop browser mode. Students hold a molecule above their desk, scrub a reaction back and forth along its energy profile next to a linked 2D drawing, and solve exercises that are checked against the 3D geometry.

The lesson content is produced offline by a Python *mechanism compiler*. Its stages are:

1. RDKit structures;
2. GFN2-xTB transition states and IRCs;
3. bond orders and curved arrows;
4. electron density as Gaussian splats;
5. lesson packages.

**Status:** planning and verification, week 1 of 12. Start with [docs/README.md](docs/README.md).

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Master plan, WBS, schedule, risks, decisions, literature review |
| `pipeline/` | Mechanism compiler (Python, runs in WSL2) |
| `schema/` | JSON Schemas: reaction definition, lesson package, golden vectors, telemetry |
| `content/` | Reaction and exercise definitions |
| `validators/` | Golden test vectors and the Python reference validators |
| `client/` | The client app: three.js/WebXR is the current lean ([ADR-02](docs/plan/05-decisions.md)) |
| `tools/review/` | Arrow review tool |
| `study/` | Study protocol and blank forms — never participant data |

## Team

- Eyüp Ahmet Başaran
- Kübra Rengin Çetin
- Advisor: Barış Akgün

## Way of working

- After the initial import, every change goes through a pull request reviewed by the other team member. Nobody pushes directly to `main` ([master plan §12](docs/plan/00-master-plan.md)).
- AI coding assistants are used under Koç University's generative-AI policy:
  - every AI-generated change is reviewed and tested by a team member before it is merged;
  - AI use is logged in [docs/ai-usage.md](docs/ai-usage.md).
- Participant data never enters this repository.

## License

Not chosen yet.
