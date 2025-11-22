import React, { useState } from 'react';
import { uploadReference } from '../api';
import './ReferenceUpload.css';

interface ReferenceUploadProps {
  onUploadComplete: (referenceImageId: string, referenceImageUrl: string) => void;
}

const ReferenceUpload: React.FC<ReferenceUploadProps> = ({ onUploadComplete }) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [uploadedUrl, setUploadedUrl] = useState<string | null>(null);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setError(null);

    try {
      const result = await uploadReference(file);
      setUploadedUrl(result.reference_image_url);
      onUploadComplete(result.reference_image_id, result.reference_image_url);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="reference-upload">
      <h3>Reference Image (Optional)</h3>
      <p className="upload-hint">Upload an image to influence the design</p>
      
      <label className="upload-button">
        {uploading ? 'Uploading...' : 'Choose Image'}
        <input
          type="file"
          accept="image/*"
          onChange={handleFileChange}
          disabled={uploading}
          style={{ display: 'none' }}
        />
      </label>

      {error && <div className="upload-error">{error}</div>}
      
      {uploadedUrl && (
        <div className="uploaded-preview">
          <img src={uploadedUrl} alt="Reference" />
          <p>✓ Reference uploaded</p>
        </div>
      )}
    </div>
  );
};

export default ReferenceUpload;
