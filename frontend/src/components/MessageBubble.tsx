import React from 'react';
import type { ChatMessage } from '../types';
import './MessageBubble.css';

interface MessageBubbleProps {
  message: ChatMessage;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  // Check if message contains an image URL in markdown format
  const imageMatch = message.content.match(/!\[.*?\]\((https?:\/\/[^)]+)\)/);
  
  if (imageMatch) {
    const imageUrl = imageMatch[1];
    const textBeforeImage = message.content.substring(0, message.content.indexOf('!['));
    const textAfterImage = message.content.substring(message.content.indexOf(')', message.content.indexOf('![')) + 1);
    
    return (
      <div className={`message-bubble ${message.role}`}>
        <div className="message-content">
          {textBeforeImage && <div style={{ whiteSpace: 'pre-line', marginBottom: '12px' }}>{textBeforeImage}</div>}
          <img src={imageUrl} alt="Tattoo Design" style={{ maxWidth: '100%', borderRadius: '8px', marginBottom: '12px' }} />
          {textAfterImage && <div style={{ whiteSpace: 'pre-line' }}>{textAfterImage}</div>}
        </div>
      </div>
    );
  }
  
  // Format regular messages with proper line breaks
  return (
    <div className={`message-bubble ${message.role}`}>
      <div className="message-content" style={{ whiteSpace: 'pre-line' }}>
        {message.content}
      </div>
    </div>
  );
};

export default MessageBubble;
