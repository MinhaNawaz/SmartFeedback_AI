"""Gradio entry point for the SmartFeedback AI Space."""
import os

import gradio as gr

from smartfeedback.models import HuggingFaceModels
from smartfeedback.presentation import analyze_for_ui, reset_fields
from smartfeedback.service import FeedbackAnalyzer

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

EXAMPLES = [
    ["The lecturer is an excellent teacher and explains every topic clearly. I really enjoyed the discussions and the helpful examples. The course materials were well organized and easy to follow."],
    ["I really love the lecturer's explanations and enjoy every lesson. I hate the outdated laboratory computers and unreliable internet. The computers frequently freeze during programming exercises."],
    ["I am very disappointed with how the laboratory was managed. The computers are terrible and the internet never works. These problems prevented me from completing the programming exercises on time."],
    ["The examination instructions were unclear and the marking criteria were not explained. I would appreciate more detailed feedback on my assignments."],
]
CSS = """
.gradio-container {max-width: 1160px !important; margin: auto !important;}
#sf-header {padding: 22px 26px 19px; background: #143047; border-radius: 12px; color: white;}
#sf-header h1, #sf-header p {color:white !important; margin: 0;}
#sf-header p {margin-top:8px; color:#c9e1e7 !important;}
#sf-header .eyebrow {font-size:12px; letter-spacing:.12em; font-weight:600; color:#7fddd3 !important;}
#sf-status textarea {font-weight:500;}
#sf-input textarea {min-height: 172px;}
"""

analyzer = FeedbackAnalyzer(HuggingFaceModels())


def build_app(service=analyzer):
    """Construct the UI; no model weights are downloaded by this function."""
    with gr.Blocks(title="SmartFeedback AI", theme=gr.themes.Soft(
        primary_hue="teal", secondary_hue="slate"), css=CSS,
        analytics_enabled=False) as demo:
        gr.HTML('<div id="sf-header">'
                '<h1>SmartFeedback AI</h1><p>Turn anonymous student comments into interpretable insights.</p></div>')
        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                gr.Markdown("### Enter feedback")
                feedback = gr.Textbox(label="Anonymous English feedback",
                    placeholder="Describe your experience with teaching, coursework, labs or student support...",
                    lines=7, max_lines=12, elem_id="sf-input")
                gr.Markdown("4 or more words · Maximum 1,200 characters · Do not include names or personal data.")
                with gr.Row():
                    analyze = gr.Button("Analyze feedback", variant="primary", scale=3)
                    reset = gr.Button("Clear", scale=1)
                gr.Examples(EXAMPLES, feedback, label="Try an example")
                status = gr.Textbox(label="Status", interactive=False, lines=2, elem_id="sf-status")
            with gr.Column(scale=7):
                gr.Markdown("### Analysis results")
                with gr.Row():
                    sentiment = gr.Textbox(label="Overall sentiment", interactive=False)
                    category = gr.Textbox(label="Primary feedback category", interactive=False)
                with gr.Row():
                    sentiment_scores = gr.Label(label="Whole-text sentiment scores", num_top_classes=3)
                    category_scores = gr.Label(label="Top category scores", num_top_classes=4)
                summary = gr.Textbox(label="AI summary", lines=4, interactive=False)
                counts = gr.Textbox(label="Length comparison", interactive=False)
                gr.Markdown("Scores are model estimates, not verified accuracy. A mixed label uses sentence-level evidence. "
                    "Summaries may omit or misstate details. Always review the original comment.")
        gr.Markdown("**Models:** multilingual DistilBERT · DeBERTa zero-shot classifier · T5-small summarizer. "
                    "The first request may be slow while models download. Mixed summaries select high-confidence sentence evidence.")
        outputs = [status, sentiment, sentiment_scores, category, category_scores, summary, counts]
        analyze.click(lambda raw: analyze_for_ui(service, raw), feedback, outputs,
                      api_name="analyze", concurrency_limit=1)
        reset.click(reset_fields, None, [feedback, *outputs], queue=False, api_name=False)
    return demo


demo = build_app()
if __name__ == "__main__":
    demo.queue(max_size=8, default_concurrency_limit=1).launch(
        server_name="0.0.0.0", show_error=False, share=False)
