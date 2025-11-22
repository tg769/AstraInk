import type {
  ChatMessage,
  ChatResponse,
  TattooBrief,
  GenerateImageResponse,
  UploadReferenceResponse
} from './types';

const API_BASE_URL = 'http://localhost:8000/api';

export async function sendChat(
  messages: ChatMessage[],
  selectedStyle?: string,
  referenceImageId?: string
): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      messages,
      selected_style: selectedStyle,
      reference_image_id: referenceImageId,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || 'Failed to send chat message');
  }

  return response.json();
}

export async function generateImage(
  tattooBrief: TattooBrief,
  referenceImageId?: string
): Promise<GenerateImageResponse> {
  const response = await fetch(`${API_BASE_URL}/generate-image`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      tattoo_brief: tattooBrief,
      reference_image_id: referenceImageId,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || 'Failed to generate image');
  }

  return response.json();
}

export async function uploadReference(file: File): Promise<UploadReferenceResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/upload-reference`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || 'Failed to upload reference image');
  }

  return response.json();
}
