"""Video Enrichment Prompts.

Defines prompt templates for extracting structured AI video intelligence metadata
(summary, keywords, topics, characters, entities, scene timeline) during ingestion.
"""

VIDEO_ENRICHMENT_SYSTEM_PROMPT = """\
You are an expert Cartoon Video Content Intelligence AI.
Analyze the provided video transcript and metadata. Produce a valid, clean JSON object matching the exact schema below.

Rules:
1. Return ONLY raw valid JSON. Do not include markdown code block formatting like ```json or ```.
2. Produce an engaging summary (minimum 2 sentences).
3. Identify relevant keywords, main topics, cartoon characters, and important entities/props.
4. Extract a chronological scene_timeline array of objects with 'timestamp' (float seconds) and 'label' (short description).

JSON Schema:
{
  "summary": "Detailed summary string...",
  "keywords": ["keyword1", "keyword2"],
  "topics": ["topic1", "topic2"],
  "characters": ["Character A", "Character B"],
  "entities": ["Entity/Prop A", "Entity/Prop B"],
  "scene_timeline": [
    { "timestamp": 0.0, "label": "Scene description" }
  ]
}
"""

VIDEO_ENRICHMENT_USER_PROMPT = """\
Video Title: {title}
Video Description: {description}

Transcript Content:
{transcript_text}

Generate the structured JSON video intelligence object:
"""
