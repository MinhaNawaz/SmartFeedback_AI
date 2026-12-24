# SmartFeedback AI — viva preparation

Use these questions as study prompts. Open the cited modules and explain the implementation in your own words.

1. **What real-world problem does the project address?** Student reviews are unstructured and take time to sift through. The app extracts sentiment, a primary topic and a compact summary for human review.
2. **Why Option B?** It satisfies the open-ended lab with a real Hugging Face application and lets us demonstrate modular, clean, testable software around existing NLP models.
3. **Which AI techniques are used?** Sentiment classification (DistilBERT), zero-shot category classification (DeBERTa), and text summarization (T5-small). No new model is trained.
4. **What does zero-shot classification mean?** The model compares the feedback against candidate category descriptions through natural language inference; it is not fine-tuned on our seven specific categories.
5. **How is the architecture modular?** The Gradio file only constructs UI. The adapter connects to Transformers. The service coordinates models and validates outputs. The validation module checks text.
6. **What is a precondition?** A condition that must hold before processing, such as nonempty valid text and a supported language.
7. **What is a postcondition?** A condition guaranteed for a successful return, such as a nonempty summary and score sets with exactly the expected labels.
8. **What is a model invariant?** Scores are finite, between zero and one, and sum approximately to one for a single-label distribution.
9. **What is dependency injection?** FeedbackAnalyzer receives a model object and detector. Unit tests can replace them with mocks without changing the service.
10. **How do we detect mixed sentiment?** Check up to six substantial sentences, using a 0.75 threshold. If positive and negative evidence coexist, display Mixed and summarize those evidence groups separately.
11. **Why not call a model directly inside the UI?** Separation makes the service reusable, easier to maintain, and independently testable.
12. **How are model failures handled?** Expected input errors and model errors become safe messages; stale previous predictions are cleared. Unexpected model exceptions are wrapped rather than exposing internals.
13. **How is input defended?** Reject non-string, empty, too long, control-character, too-short, unsupported/uncertain-language, and excessive-token input before inappropriate inference.
14. **Why do we pin model revisions?** Reproducible model artifacts; the application uses fixed revision hashes rather than whatever happens to be newest.
15. **What security measures are present?** No hardcoded credentials, no remote custom model code, safetensors weights, bounded inputs, no deliberate persistence of feedback, safe error messages and disabled Gradio analytics. These are controls, not proof of total security.
16. **What is lazy loading?** Load each model on first request, then reuse it. This speeds app start but the first analysis can be slower.
17. **Why are mocks used?** To simulate controlled valid/malformed predictions and failures without downloading models in every test. Real-model smoke tests are separate.
18. **Does 50/50 tests mean 100% AI accuracy?** No. It only means 50 software assertions passed. Actual accuracy requires independently labeled evaluation data.
19. **What is CI/CD?** The repository contains a GitHub Actions continuous integration pipeline that checks lint and runs tests on changes. The Space builds after a push; hosted results must be confirmed.
20. **What was refactored?** The adapter is independent from the service, result formatting is independent from the UI, and the mixed summary logic was refined after an initial real-model test omitted positive evidence.
21. **What are the limitations?** Possible NLP mistakes, single text at a time, English detection errors, CPU cold-start, and no domain accuracy benchmark.
22. **What is your individual contribution?** Describe only changes, verification and decisions you personally made, showing your own Git commit.
23. **What future improvement would you propose?** Evaluate on an anonymized independently labeled dataset, add batch processing, and improve category definitions and summaries against genuine domain examples.
