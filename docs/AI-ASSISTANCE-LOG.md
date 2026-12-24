# AI-assistance log — SE321L OEL

The assignment permits AI-assisted tools, provided the student verifies output for correctness, maintainability and security. This is a truthful record of assistance during prototype construction. It is not a claim of independent student work.

| Activity | AI contribution | Verification performed in this environment |
|---|---|---|
| Requirements analysis | Compared assignment Options A–C; recommended Option B and proposed student feedback analysis. | Read the provided NIIT OEL description and rubric. |
| Software construction | Designed validation, service, adapter, error classes, UI, result contracts and documentation; implemented prototype with assistance. | Ran 50 PyTest cases; built the Gradio UI; ran lint; ran actual pretrained models on synthetic inputs. |
| Model choice | Selected three public pretrained models and fixed their repository revisions. | Verified model cards and revision IDs; loaded actual safetensors weights locally. |
| Refactoring | Added defensive score validation, token limits, consistent controlled errors, lazy loading and sentence-level mixed sentiment handling. | Re-ran the tests after modifications and generated actual live results. |
| Test evidence | Created test cases, local test records, actual model outputs and Gradio HTTP API evidence. | Executed locally using real code; model adapter mocks used for unit tests only. Browser screenshots remain pending. |
| Deployment and documentation | Prepared GitHub Actions workflow and Hugging Face configuration; created a draft report, presentation and viva material. | Local Git history exists; hosted GitHub and Hugging Face verification remain pending. |

## Student contribution — complete truthfully before submission

| Date | My independent modification or decision | How I verified correctness, security and maintainability | Commit / evidence |
|---|---|---|---|
| [date] | [Your modification] | [Your checks] | [Commit hash or screenshot] |
| [date] | [Your deployment and tests] | [Actual hosted results] | [Repository and Space URLs] |

Suggested concrete contribution: add a **new feedback category** (e.g. “Library and learning resources”), update the category definitions and corresponding test, run a genuine comment about that category, and commit the work with your own rationale. Alternatively add an anonymization reminder or adjust the UI and test the changes. Do not claim modifications you have not carried out.
