import { Sparkles, Cpu, Zap, Bot } from 'lucide-react';

const MODEL_OPTIONS = [
  {
    value: 'pollinations',
    label: 'Free Service (Pollinations)',
    icon: <Zap size={15} />,
    description: 'Fast & free — no API key needed',
    color: '#22d3ee',
  },
  {
    value: 'huggingface',
    label: 'Hugging Face (SD 2.1)',
    icon: <Cpu size={15} />,
    description: 'Stable Diffusion via HF Inference API',
    color: '#f59e0b',
  },
  {
    value: 'gemini',
    label: 'Gemini Image',
    icon: <Bot size={15} />,
    description: "Google Gemini native image model",
    color: '#818cf8',
  },
  {
    value: 'runway',
    label: 'RunwayML Gen-4',
    icon: <Sparkles size={15} />,
    description: "Premium high-quality AI images",
    color: '#ec4899',
  },
];

const ImageGeneratorForm = ({
  prompt, setPrompt,
  type, setType,
  size, setSize,
  model, setModel,
  handleGenerate, isLoading
}) => {
  const selectedModel = MODEL_OPTIONS.find(m => m.value === model);

  return (
    <form onSubmit={handleGenerate}>
      {/* AI Model selector */}
      <div className="form-group" style={{ marginBottom: '1.5rem' }}>
        <label className="form-label" htmlFor="model-select">
          AI Engine
        </label>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))',
            gap: '0.75rem',
          }}
        >
          {MODEL_OPTIONS.map((option) => {
            const active = model === option.value;
            return (
              <button
                key={option.value}
                type="button"
                id={`model-${option.value}`}
                onClick={() => setModel(option.value)}
                disabled={isLoading}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  gap: '0.35rem',
                  padding: '0.85rem 0.5rem',
                  borderRadius: '12px',
                  border: `2px solid ${active ? option.color : 'rgba(255,255,255,0.1)'}`,
                  background: active
                    ? `${option.color}18`
                    : 'rgba(255,255,255,0.04)',
                  color: active ? option.color : 'rgba(255,255,255,0.6)',
                  cursor: isLoading ? 'not-allowed' : 'pointer',
                  transition: 'all 0.2s ease',
                  fontSize: '0.78rem',
                  fontWeight: active ? 600 : 400,
                  textAlign: 'center',
                  lineHeight: 1.3,
                }}
              >
                <span style={{ color: active ? option.color : 'rgba(255,255,255,0.5)' }}>
                  {option.icon}
                </span>
                <span>{option.label}</span>
                <span
                  style={{
                    fontSize: '0.68rem',
                    opacity: 0.7,
                    fontWeight: 400,
                    color: active ? option.color : 'rgba(255,255,255,0.4)',
                  }}
                >
                  {option.description}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
        <div className="form-group">
          <label className="form-label" htmlFor="type-select">
            Creative Type
          </label>
          <select
            id="type-select"
            className="form-select"
            value={type}
            onChange={(e) => setType(e.target.value)}
            disabled={isLoading}
          >
            <option value="Instagram post">Instagram Post</option>
            <option value="flyer">Marketing Flyer</option>
            <option value="banner">Website Banner</option>
            <option value="ad creative">Ad Creative</option>
          </select>
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="size-select">
            Post Size
          </label>
          <select
            id="size-select"
            className="form-select"
            value={size}
            onChange={(e) => setSize(e.target.value)}
            disabled={isLoading}
          >
            <option value="1080x1080">Square (1:1)</option>
            <option value="1080x1350">Portrait (4:5)</option>
            <option value="1080x566">Landscape (1.91:1)</option>
          </select>
        </div>
      </div>

      <div className="form-group" style={{ marginBottom: '2rem' }}>
        <label className="form-label" htmlFor="prompt-input">
          Description
        </label>
        <textarea
          id="prompt-input"
          className="form-input"
          rows="5"
          placeholder="e.g. Generate a festive Diwali post with vibrant corporate colors..."
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          disabled={isLoading}
          style={{ resize: 'none' }}
        />
      </div>

      <button
        type="submit"
        className="btn btn-primary"
        disabled={isLoading || !prompt.trim()}
      >
        {isLoading ? (
          `Creating with ${selectedModel?.label || 'AI'}...`
        ) : (
          <>
            <Sparkles size={18} />
            Generate Branded Post
          </>
        )}
      </button>
    </form>
  );
};

export default ImageGeneratorForm;
