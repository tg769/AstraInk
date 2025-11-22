import React from 'react';
import { TATTOO_STYLES } from '../types';
import './StyleSelector.css';

interface StyleSelectorProps {
  selectedStyle: string | null;
  onSelectStyle: (style: string) => void;
}

const StyleSelector: React.FC<StyleSelectorProps> = ({ 
  selectedStyle, 
  onSelectStyle 
}) => {
  return (
    <div className="style-selector">
      <h3>Tattoo Styles</h3>
      <p className="style-hint">Select a style you like (optional - the AI can help you choose)</p>
      <div className="style-grid">
        {TATTOO_STYLES.map((style) => (
          <button
            key={style}
            className={`style-button ${selectedStyle === style ? 'selected' : ''}`}
            onClick={() => onSelectStyle(style)}
          >
            {style}
          </button>
        ))}
      </div>
      {selectedStyle && (
        <div className="selected-style-info">
          Selected: <strong>{selectedStyle}</strong>
        </div>
      )}
    </div>
  );
};

export default StyleSelector;
