import gradio as gr
import requests
import base64
import os
import time
import json
import shutil
from pathlib import Path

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


def prepare_video_job(source_image, motion_prompt, duration, aspect_ratio):
    """Package an image and motion instructions for the next video backend."""
    if not source_image:
        return None, "Сначала загрузи исходное изображение."

    try:
        job_id = time.strftime("%Y%m%d_%H%M%S")
        job_dir = Path(OUTPUT_DIR) / "video_jobs" / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        source_path = Path(source_image)
        image_copy = job_dir / f"source{source_path.suffix.lower() or '.png'}"
        shutil.copy2(source_path, image_copy)

        job = {
            "job_id": job_id,
            "task": "image_to_video",
            "source_image": image_copy.name,
            "motion_prompt": motion_prompt.strip(),
            "duration_seconds": int(duration),
            "aspect_ratio": aspect_ratio,
            "status": "prepared_not_rendered",
            "note": "This is a prepared job package. A video generation backend is not connected yet."
        }

        job_file = job_dir / "video_job.json"
        job_file.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")

        return str(job_file), (
            f"Задание подготовлено: {job_id}. "
            "Это ещё не видео: пакет содержит изображение и настройки движения."
        )
    except Exception as error:
        return None, f"Не удалось подготовить задание: {error}"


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
        gr.Markdown(
            "## Подготовка image-to-video\n"
            "Загрузи кадр и опиши движение камеры или объекта. "
            "Сейчас студия подготовит пакет задания. Сам рендер видео подключим "
            "следующим этапом через совместимый backend. На Mac с 8 GB памяти "
            "локальная генерация видео может быть нестабильной."
        )
        source_image = gr.Image(label="Source image", type="filepath")
        motion_prompt = gr.Textbox(
            label="Motion prompt",
            lines=4,
            value="The subject moves naturally, subtle breathing, cloth gently moving in the wind, slow cinematic camera push-in. Preserve the original face and composition."
        )
        with gr.Row():
            duration = gr.Slider(2, 6, value=4, step=1, label="Clip duration (seconds)")
            aspect_ratio = gr.Dropdown(["16:9", "9:16", "1:1"], value="16:9", label="Aspect ratio")
        prepare = gr.Button("Prepare video task", variant="primary")
        job_file = gr.File(label="Prepared video task (JSON)")
        video_status = gr.Textbox(label="Status", interactive=False)
        prepare.click(
            prepare_video_job,
            inputs=[source_image, motion_prompt, duration, aspect_ratio],
            outputs=[job_file, video_status]
        )

    with gr.Tab("Projects"):
        gr.Markdown("## Seneca — Biography")
        gr.Markdown("5 scenes validated successfully.")


if __name__ == "__main__":
    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        theme=gr.themes.Soft()
    )
