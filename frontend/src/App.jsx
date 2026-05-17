import { useState } from 'react';
import ImageGeneratorForm from './components/ImageGeneratorForm';
import ImagePreview from './components/ImagePreview';

function App() {
  const [prompt, setPrompt] = useState('');
  const [type, setType] = useState('Instagram post');
  const [size, setSize] = useState('1080x1080');
  const [model, setModel] = useState('pollinations');
  const [image, setImage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [enhancedPrompt, setEnhancedPrompt] = useState('');
  const [usedMethod, setUsedMethod] = useState('');

  const handleGenerate = async (e) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setIsLoading(true);
    setError(null);
    setImage(null);
    setEnhancedPrompt('');
    setUsedMethod('');

    try {
      const response = await fetch('http://localhost:8080/generate-image', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ prompt, type, size, model }),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Failed to generate image');
      }

      const data = await response.json();
      setImage(data.image);
      setEnhancedPrompt(data.enhanced_prompt);
      setUsedMethod(data.method);
      
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <span className="badge">Square Bits AI</span>
        <h1 className="title">Creative Studio</h1>
        <p className="subtitle">
          Generate high-quality, branded social media posts instantly. 
          Optimized for Square Bits with automatic logo and copyright integration.
        </p>
      </header>

      <main className="main-content">
        <div className="glass-card">
          <ImageGeneratorForm 
            prompt={prompt} 
            setPrompt={setPrompt} 
            type={type} 
            setType={setType} 
            size={size}
            setSize={setSize}
            model={model}
            setModel={setModel}
            handleGenerate={handleGenerate} 
            isLoading={isLoading} 
          />
        </div>
        
        <div className="glass-card">
          <ImagePreview 
            image={image} 
            isLoading={isLoading} 
            error={error} 
            enhancedPrompt={enhancedPrompt}
            usedMethod={usedMethod}
          />
        </div>
      </main>
    </div>
  );
}

export default App;
