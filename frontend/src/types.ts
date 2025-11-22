export type Role = "user" | "assistant";

export interface ChatMessage {
  role: Role;
  content: string;
}

export interface TattooBrief {
  concept: string;
  meaning: string;
  style: string;
  size: string;
  orientation: string;
  placement: string;
  detail_level: string;
  color: string;
  has_text: boolean;
  text_content: string;
  text_style: string;
  extra_elements: string;
  avoid: string;
  reference_image_used: boolean;
  reference_image_id: string | null;
}

export type ReplyType = "question" | "brief_ready";

export interface ChatResponse {
  reply_type: ReplyType;
  assistant_message: string;
  tattoo_brief?: TattooBrief;
}

export interface GenerateImageResponse {
  image_url: string;
}

export interface UploadReferenceResponse {
  reference_image_id: string;
  reference_image_url: string;
}

export const TATTOO_STYLES = [
  "Minimal line-art",
  "Geometric",
  "Realistic",
  "Traditional / Old school",
  "Japanese",
  "Fine-line",
  "Dotwork",
  "Abstract",
  "Tribal",
  "Script (words/phrases)",
  "Blackwork"
];
