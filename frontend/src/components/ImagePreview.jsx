import { Download, ImageIcon, AlertCircle } from 'lucide-react';

const ImagePreview = ({ image, isLoading, error, enhancedPrompt }) => {
  const handleDownload = () => {
    if (!image) return;
    
    const a = document.createElement('a');
    a.href = image;
    a.download = `creative_${Date.now()}.jpg`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  return (
    <div className="preview-container">
      <div className="image-wrapper">
        {isLoading ? (
          <div className="loader-container">
            <div className="spinner"></div>
            <div className="loading-text">Crafting your masterpiece...</div>
          </div>
        ) : error ? (
          <div className="empty-state" style={{ color: '#ef4444' }}>
            <AlertCircle className="empty-icon" style={{ opacity: 1 }} />
            <p style={{ textAlign: 'center' }}>{error}</p>
          </div>
        ) : image ? (
          <img src={image} alt="Generated Creative" className="generated-image" />
        ) : (
          <div className="empty-state">
            <ImageIcon className="empty-icon" />
            <p>Your generated creative will appear here</p>
          </div>
        )}
      </div>

      {image && !isLoading && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {enhancedPrompt && (
            <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', padding: '0.75rem', background: 'rgba(0,0,0,0.2)', borderRadius: '0.5rem' }}>
              <strong>Enhanced Prompt Used:</strong> {enhancedPrompt}
            </div>
          )}
          <button onClick={handleDownload} className="btn btn-secondary">
            <Download size={18} />
            Download Creative
          </button>
        </div>
      )}
    </div>
  );
};

export default ImagePreview;
