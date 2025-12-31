import gradio as gr
import os

from src.file_loader import load_file
from src.preprocessor import TextPreprocessor
from src.extractor import TopicExtractor
from src.web_fetcher import WebResourceFetcher
from src.summarizer import ContentSummarizer

API_KEYS = ["677e23d7f857350e19d6628d09c2f7e56650487d45c51f804060b630810d4dbe"]
DOMAIN_KEYWORDS_PATH = "data/domain_keywords.csv"

print("Initializing System...")
preprocessor = TextPreprocessor()
extractor = TopicExtractor(domain_keywords_path=DOMAIN_KEYWORDS_PATH)
fetcher = WebResourceFetcher(api_keys=API_KEYS)
summarizer = ContentSummarizer()

def process_upload(file_obj):
    if file_obj is None:
        return "No file selected.", gr.update(choices=[])

    try:
        raw_text = load_file(file_obj.name)
        if not raw_text:
            return "Error: Could not extract text from file.", gr.update(choices=[])

        clean_text = preprocessor.clean_and_process(raw_text)
        topics_data = extractor.hybrid_extraction(clean_text, top_n=8)
        topic_names = [t[0] for t in topics_data]

        status_msg = f"Success! Extracted {len(topic_names)} topics from {os.path.basename(file_obj.name)}."
        return status_msg, gr.update(choices=topic_names, value=None, interactive=True)

    except Exception as e:
        return f"Error processing file: {str(e)}", gr.update(choices=[])

def fetch_resources_for_topic(topic):
    if not topic:
        return "Please select a topic.", gr.update(choices=[])

    links_data = fetcher.fetch_links(topic)

    link_choices = []
    if links_data:
        for item in links_data:
            label = f"{item['title']} ({item['link'][:30]}...)"
            link_choices.append((label, item['link']))

        return f"Found {len(links_data)} resources for '{topic}'.", gr.update(choices=link_choices, value=None, interactive=True)
    else:
        return "No resources found.", gr.update(choices=[])

def summarize_resource(url):
    if not url:
        return "", ""

    result = summarizer.get_summary(url)

    if result['status'] == 'success':
        return result['title'], result['summary']
    else:
        return "Error", result['summary']

with gr.Blocks(title="Lecture Note Assistant") as demo:
    gr.Markdown("# Automated Topic Extraction & Resource Integration")
    gr.Markdown("Upload your Lecture Notes (PDF/PPTX) to get curated study materials.")

    with gr.Row():
        with gr.Column(scale=1):
            file_input = gr.File(label="Upload Lecture Note", file_types=[".pdf", ".pptx"])
            status_box = gr.Textbox(label="System Status", interactive=False)
            topic_dropdown = gr.Dropdown(label="Extracted Topics", choices=[], interactive=False)
            link_dropdown = gr.Dropdown(label="Web Resources", choices=[], interactive=False)

        with gr.Column(scale=2):
            summary_title = gr.Textbox(label="Article Title", interactive=False)
            summary_content = gr.TextArea(label="Summary Gist", lines=15, interactive=False)

    file_input.upload(
        fn=process_upload,
        inputs=file_input,
        outputs=[status_box, topic_dropdown]
    )

    topic_dropdown.change(
        fn=fetch_resources_for_topic,
        inputs=topic_dropdown,
        outputs=[status_box, link_dropdown]
    )

    link_dropdown.change(
        fn=summarize_resource,
        inputs=link_dropdown,
        outputs=[summary_title, summary_content]
    )

if __name__ == "__main__":
    demo.launch(share=False)
