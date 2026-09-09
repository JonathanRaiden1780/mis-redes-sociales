# Edge TTS Voice List

Available voices for Microsoft Edge Text-to-Speech (free, no API key needed).

## Default Voices by Language

| Language | Code | Default Voice |
|----------|------|---------------|
| Spanish | `es` | es-ES-ElviraNeural |
| Spanish (Mexico) | `es-mx` | es-MX-DaliaNeural |
| English (US) | `en` | en-US-JennyNeural |
| English (UK) | `en-gb` | en-GB-SoniaNeural |
| Portuguese | `pt` | pt-PT-RaquelNeural |
| French | `fr` | fr-FR-DeniseNeural |
| German | `de` | de-DE-KatjaNeural |
| Italian | `it` | it-IT-ElsaNeural |

## Usage

### Python (edge-tts)
```python
import edge_tts

async def generate(text, voice="es-ES-ElviraNeural", output="output.mp3"):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output)
```

### JavaScript (browser)
```javascript
const utterance = new SpeechSynthesisUtterance(text);
utterance.lang = 'es-ES';
utterance.rate = 1.0;
speechSynthesis.speak(utterance);
```

### Rate Adjustment
```python
# Faster
communicate = edge_tts.Communicate(text, voice, rate="+10%")

# Slower
communicate = edge_tts.Communicate(text, voice, rate="-10%")
```

## Voice Characteristics

### Spanish Voices
- **es-ES-ElviraNeural** (default): Neutral Spanish from Spain
- **es-MX-DaliaNeural**: Mexican Spanish, warm tone
- **es-AR-ElenaNeural**: Argentine Spanish
- **es-CO-SalomeNeural**: Colombian Spanish
- **es-CL-LorenzoNeural**: Chilean Spanish
- **es-PE-CamilaNeural**: Peruvian Spanish

### English Voices
- **en-US-JennyNeural** (default): American English, friendly
- **en-GB-SoniaNeural**: British English, professional
- **en-AU-NatashaNeural**: Australian English
- **en-CA-ClaraNeural**: Canadian English
- **en-IN-NeerjaNeural**: Indian English

### Other Languages
- **fr-FR-DeniseNeural**: French
- **de-DE-KatjaNeural**: German
- **it-IT-ElsaNeural**: Italian
- **pt-PT-RaquelNeural**: European Portuguese
- **pt-BR-FranciscaNeural**: Brazilian Portuguese
- **ja-JP-NanamiNeural**: Japanese
- **ko-KR-SunHiNeural': Korean
- **zh-CN-XiaoxiaoNeural**: Mandarin Chinese

## Getting Full Voice List

### Python
```python
import asyncio
import edge_tts

async def list_voices():
    voices = await edge_tts.list_voices()
    for voice in voices:
        if voice["Locale"].startswith("es"):
            print(f'{voice["ShortName"]}: {voice["FriendlyName"]}')

asyncio.run(list_voices())
```

### JavaScript (Node.js)
```javascript
const { listVoices } = require('edge-tts');

listVoices().then(voices => {
  voices.filter(v => v.Locale.startsWith('es')).forEach(v => {
    console.log(`${v.ShortName}: ${v.FriendlyName}`);
  });
});
```

## Voice Selection Strategy

### For Social Media Content
- **Instagram Reels / TikTok**: Use language-matched voice for target audience
- **YouTube**: Match voice to content language
- **Professional**: Use Neural voices for best quality

### For Accessibility
- Always provide language options
- Consider slower rates for educational content
- Test voice clarity on mobile devices

## Limitations

- **Internet required**: Edge TTS is cloud-based
- **Rate limits**: Microsoft may throttle excessive usage
- **Character limit**: ~10,000 characters per request (split longer texts)
- **No emotional control**: Cannot change tone/emotion mid-sentence
- **No SSML**: Limited markup support compared to Azure Speech

## Alternatives

| Service | Free Tier | Offline | Quality |
|---------|-----------|---------|---------|
| Edge TTS | Unlimited | No | Good |
| Azure Speech | 5M chars/month | No | Excellent |
| ElevenLabs | 10K chars/month | No | Best |
| Piper | Unlimited | Yes | Good |
| Coqui TTS | Unlimited | Yes | Very Good |

## Implementation Example

```python
import edge_tts
import asyncio

# Voice mapping by language code
VOICES = {
    "es": "es-ES-ElviraNeural",
    "en": "en-US-JennyNeural",
    "fr": "fr-FR-DeniseNeural",
    "de": "de-DE-KatjaNeural",
    "it": "it-IT-ElsaNeural",
    "pt": "pt-PT-RaquelNeural",
    "ja": "ja-JP-NanamiNeural",
    "zh": "zh-CN-XiaoxiaoNeural",
}

async def generate_tts(text: str, language: str = "es", output: str = "output.mp3"):
    voice = VOICES.get(language, "es-ES-ElviraNeural")
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output)
    return output
```
