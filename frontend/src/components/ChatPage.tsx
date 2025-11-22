import React, { useState } from 'react';
import type { ChatMessage, TattooBrief } from '../types';
import { sendChat, generateImage } from '../api';
import MessageList from './MessageList';
import InputBar from './InputBar';
import StyleSelector from './StyleSelector';
import ReferenceUpload from './ReferenceUpload';
import DesignPreview from './DesignPreview';
import './ChatPage.css';

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'assistant',
      content: 'Hi! I\'m AstraInk, your AI tattoo consultant. Tell me about the tattoo idea you have in mind, and I\'ll help you design it!'
    }
  ]);
  const [selectedStyle, setSelectedStyle] = useState<string | null>(null);
  const [tattooBrief, setTattooBrief] = useState<TattooBrief | null>(null);
  const [referenceImageId, setReferenceImageId] = useState<string | null>(null);
  const [referenceImageUrl, setReferenceImageUrl] = useState<string | null>(null);
  const [generatedImageUrl, setGeneratedImageUrl] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);

  const generateDesignAutomatically = async (brief: TattooBrief) => {
    console.log('Auto-generating design with brief:', brief);
    setIsGenerating(true);
    setGeneratedImageUrl(null);
    
    const generatingMsg: ChatMessage = {
      role: 'assistant',
      content: '🎨 Creating your tattoo design... This may take 10-15 seconds.'
    };
    setMessages(prev => [...prev, generatingMsg]);
    
    try {
      const response = await generateImage(brief, referenceImageId || undefined);
      console.log('Image generation response:', response);
      
      if (response.image_url && !response.image_url.includes('placeholder') && !response.image_url.includes('via.placeholder')) {
        setGeneratedImageUrl(response.image_url);
        const successMsg: ChatMessage = {
          role: 'assistant',
          content: `✨ Your design is ready! Here it is:\n\n![Tattoo Design](${response.image_url})\n\nLove it? Download it below or tell me what to adjust!`
        };
        setMessages(prev => [...prev, successMsg]);
      } else {
        throw new Error('Image generation returned a placeholder. Please check your Replicate API credits at https://replicate.com/account/billing');
      }
    } catch (error) {
      console.error('Image generation error:', error);
      const errorMsg: ChatMessage = {
        role: 'assistant',
        content: `❌ Sorry, couldn't generate the image.\n\n${error instanceof Error ? error.message : 'Please check backend logs for details.'}\n\nMake sure you have credits at: https://replicate.com/account/billing`
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSendMessage = async (content: string) => {
    // Add user message
    const newUserMessage: ChatMessage = { role: 'user', content };
    const updatedMessages = [...messages, newUserMessage];
    setMessages(updatedMessages);
    setIsLoading(true);
    
    // If user is requesting modifications, clear the current image
    if (generatedImageUrl) {
      setGeneratedImageUrl(null);
    }

    // Check if user is explicitly requesting generation
    const isExplicitGenerate = /\b(generate|create|make it|show me|go ahead|yes|proceed)\b/i.test(content) && tattooBrief;

    try {
      // Send to backend
      const response = await sendChat(
        updatedMessages,
        selectedStyle || undefined,
        referenceImageId || undefined
      );

      // Add assistant response
      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.assistant_message
      };
      
      // Update messages first
      const newMessages = [...updatedMessages, assistantMessage];
      setMessages(newMessages);

      // If brief is ready, save it and auto-generate
      if (response.reply_type === 'brief_ready' && response.tattoo_brief) {
        console.log('🎯 Brief ready! Reply type:', response.reply_type);
        console.log('📋 Tattoo brief:', response.tattoo_brief);
        setTattooBrief(response.tattoo_brief);
        
        // Call auto-generation - this should trigger immediately
        console.log('🚀 Calling generateDesignAutomatically...');
        await generateDesignAutomatically(response.tattoo_brief);
        console.log('✅ generateDesignAutomatically completed');
      } 
      // Also handle explicit user requests to generate
      else if (isExplicitGenerate) {
        console.log('💡 User explicitly requested generation with content:', content);
        console.log('💡 Current tattooBrief:', tattooBrief);
        if (tattooBrief) {
          await generateDesignAutomatically(tattooBrief);
        } else {
          console.warn('⚠️ No tattoo brief available to generate from');
        }
      }
      // Save brief even if not ready yet (for manual generation later)
      else if (response.tattoo_brief) {
        console.log('📝 Saving tattoo brief (not marked as ready yet)');
        console.log('Reply type was:', response.reply_type);
        console.log('Brief:', response.tattoo_brief);
        setTattooBrief(response.tattoo_brief);
        
        // If LLM says "let's bring this to life" or similar, assume brief is ready
        const aiSeemsReady = /let'?s (bring|make|create)|vision to life|ready to (generate|create)/i.test(response.assistant_message);
        if (aiSeemsReady) {
          console.log('🚨 AI seems ready but didn\'t set reply_type correctly - auto-generating anyway');
          await generateDesignAutomatically(response.tattoo_brief);
        }
      }
    } catch (error) {
      const errorMessage: ChatMessage = {
        role: 'assistant',
        content: `Sorry, I encountered an error: ${error instanceof Error ? error.message : 'Unknown error'}`
      };
      setMessages([...updatedMessages, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleStyleSelect = (style: string) => {
    if (selectedStyle === style) {
      setSelectedStyle(null);
    } else {
      setSelectedStyle(style);
      // Notify user
      const notification: ChatMessage = {
        role: 'assistant',
        content: `Great choice! I'll keep "${style}" in mind as we design your tattoo.`
      };
      setMessages([...messages, notification]);
    }
  };

  const handleReferenceUpload = (id: string, url: string) => {
    setReferenceImageId(id);
    setReferenceImageUrl(url);
    
    const notification: ChatMessage = {
      role: 'assistant',
      content: '✓ Got your reference image! I\'ll use it to influence the design.'
    };
    setMessages([...messages, notification]);
  };

  return (
    <div className="chat-page">
      <header className="app-header">
        <h1>AstraInk</h1>
        <p className="tagline">AI Tattoo Consultant & Designer</p>
      </header>

      <div className="main-container">
        <aside className="sidebar">
          <StyleSelector 
            selectedStyle={selectedStyle}
            onSelectStyle={handleStyleSelect}
          />
          
          <ReferenceUpload 
            onUploadComplete={handleReferenceUpload}
          />
        </aside>

        <main className="chat-container">
          <MessageList messages={messages} />

          {tattooBrief && !generatedImageUrl && !isGenerating && (
            <div className="generate-section">
              <button 
                onClick={() => generateDesignAutomatically(tattooBrief)}
                className="generate-button"
              >
                🎨 Generate Design
              </button>
            </div>
          )}

          {generatedImageUrl && (
            <div className="download-section">
              <DesignPreview imageUrl={generatedImageUrl} />
            </div>
          )}

          <InputBar 
            onSend={handleSendMessage}
            disabled={isLoading}
            placeholder={isLoading ? 'Thinking...' : 'Tell me about your tattoo idea...'}
          />
        </main>
      </div>
    </div>
  );
};

export default ChatPage;
