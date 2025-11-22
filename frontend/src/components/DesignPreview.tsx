import React from 'react';
import './DesignPreview.css';

interface DesignPreviewProps {
  imageUrl: string;
}

const DesignPreview: React.FC<DesignPreviewProps> = ({ imageUrl }) => {
  const handleDownload = async () => {
    try {
      // Fetch the image and download it properly
      const response = await fetch(imageUrl);
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'astraink-tattoo-design.png';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Download failed:', error);
      // Fallback: open in new tab
      window.open(imageUrl, '_blank');
    }
  };

  return (
    <div className="design-preview">
      <button onClick={handleDownload} className="download-button">
        💾 Download Your Design
      </button>
    </div>
  );
};

export default DesignPreview;
