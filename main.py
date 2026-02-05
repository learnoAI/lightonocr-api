import os
import io
import base64
from typing import Optional

import torch
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Header
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from PIL import Image
from transformers import LightOnOcrForConditionalGeneration, LightOnOcrProcessor

app = FastAPI(title="LightOnOCR-2 BBox API", version="1.0.0")

# API Key authentication
API_KEY = os.environ.get("API_KEY")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str = Depends(api_key_header)):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="API_KEY not configured")
    if api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key


# Model loading (lazy load on first request)
model = None
processor = None


def get_model():
    global model, processor
    if model is None:
        device = "cpu"
        dtype = torch.float32
        model = LightOnOcrForConditionalGeneration.from_pretrained(
            "lightonai/LightOnOCR-2-1B-bbox",
            torch_dtype=dtype,
            attn_implementation="eager",  # CPU-optimized attention
            trust_remote_code=True,
        ).to(device).eval()  # Set to eval mode
        processor = LightOnOcrProcessor.from_pretrained("lightonai/LightOnOCR-2-1B-bbox")
    return model, processor


class OCRRequest(BaseModel):
    image_base64: str
    max_tokens: int = 2048


class OCRResponse(BaseModel):
    text: str
    raw_output: str


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/ocr", response_model=OCRResponse)
async def ocr_from_base64(
    request: OCRRequest,
    api_key: str = Depends(verify_api_key)
):
    """Extract text and bounding boxes from a base64-encoded image."""
    try:
        # Decode image
        image_data = base64.b64decode(request.image_base64)
        image = Image.open(io.BytesIO(image_data)).convert("RGB")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image: {str(e)}")

    return await process_image(image, request.max_tokens)


@app.post("/ocr/upload", response_model=OCRResponse)
async def ocr_from_upload(
    file: UploadFile = File(...),
    max_tokens: int = 2048,
    api_key: str = Depends(verify_api_key)
):
    """Extract text and bounding boxes from an uploaded image file."""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image: {str(e)}")

    return await process_image(image, max_tokens)


async def process_image(image: Image.Image, max_tokens: int) -> OCRResponse:
    """Process an image with the OCR model."""
    model, processor = get_model()
    device = "cpu"
    dtype = torch.float32

    # Prepare conversation
    conversation = [{"role": "user", "content": [{"type": "image", "image": image}]}]

    # Process inputs
    inputs = processor.apply_chat_template(
        conversation,
        add_generation_prompt=True,
        tokenize=True,
        return_dict=True,
        return_tensors="pt",
    )
    inputs = {
        k: v.to(device=device, dtype=dtype) if v.is_floating_point() else v.to(device)
        for k, v in inputs.items()
    }

    # Generate with optimizations
    with torch.no_grad():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            use_cache=True,  # KV cache for faster generation
        )

    # Decode output
    input_len = inputs["input_ids"].shape[1]
    output_ids = output_ids[:, input_len:]
    raw_output = processor.batch_decode(output_ids, skip_special_tokens=False)[0]

    # Clean output (remove special tokens for text field)
    text = processor.batch_decode(output_ids, skip_special_tokens=True)[0]

    return OCRResponse(text=text, raw_output=raw_output)


@app.on_event("startup")
async def startup_event():
    """Preload model on startup to reduce first request latency."""
    print("Loading model... (this may take a few minutes on CPU)")
    get_model()
    print("Model loaded successfully!")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
