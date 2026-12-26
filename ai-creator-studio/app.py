import gradio as gr
import requests
import base64
import os
import time

DRAW_THINGS_URL = "http://127.0.0.1:7861"
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_image(subject, style, description, negative_prompt):
    prompt = f"""
    {subject},
    {description},
    visual style: {style},
    cinematic composition, historically accurate,
    detailed environment, dramatic lighting,
    professional illustration, 16:9
    """

    try:
        payload = {
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "width": 1024,
            "height": 576,
            "steps": 16,
            "batch_size": 1,
            "seed": -1
        }

        response = requests.post(
            f"{DRAW_THINGS_URL}/sdapi/v1/txt2img",
            json=payload,
            timeout=600
        )
        response.raise_for_status()

        result = response.json()

        if not result.get("images"):
            raise Exception("Draw Things returned no images.")

        image_data = result["images"][0]
        if "," in image_data:
            image_data = image_data.split(",", 1)[1]

        filename = f"image_{int(time.time())}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)

        with open(filepath, "wb") as file:
            file.write(base64.b64decode(image_data))

        return filepath, f"Image generated successfully: {filename}"

    except requests.exceptions.ConnectionError:
        return None, "Cannot connect. Check that Draw Things API Server is online."
    except Exception as error:
        return None, f"Generation error: {error}"


with gr.Blocks(title="AI Creator Studio") as app:
    gr.Markdown("# AI Creator Studio")
    gr.Markdown("Local AI image production powered by Draw Things.")

    with gr.Tab("Image Studio"):
        subject = gr.Textbox(label="Subject", value="Lucius Annaeus Seneca")

        style = gr.Dropdown(
            ["Cinematic", "Anime", "Realistic", "Historical painting"],
            value="Cinematic",
            label="Visual style"
        )

        description = gr.Textbox(
            label="Scene description",
            lines=4,
            value="Ancient Rome, Seneca sitting in his study, scrolls, marble architecture, warm candlelight"
        )

        negative_prompt = gr.Textbox(
            label="Negative prompt",
            value="low quality, blurry, distorted face, extra fingers, watermark"
        )

        generate = gr.Button("Generate Image", variant="primary")
        image = gr.Image(label="Generated image", type="filepath")
        status = gr.Textbox(label="Status", interactive=False)

        generate.click(
            generate_image,
            inputs=[subject, style, description, negative_prompt],
            outputs=[image, status]
        )

    with gr.Tab("Image to Video"):
        gr.Markdown("Image-to-video integration is the next development stage.")
        gr.File(label="Upload source image", file_types=["image"])

    with gr.Tab("Projects"):
        gr.Markdown("## Seneca — Biography")
        gr.Markdown("5 scenes validated successfully.")


if __name__ == "__main__":
    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        theme=gr.themes.Soft()
    )
