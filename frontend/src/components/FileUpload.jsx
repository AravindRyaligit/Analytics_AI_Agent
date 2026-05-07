import React, { useState, useRef } from 'react';
import { UploadCloud, CheckCircle, AlertCircle } from 'lucide-react';

export default function FileUpload({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile && selectedFile.name.endsWith('.csv')) {
      setFile(selectedFile);
      setError(null);
      setSuccess(false);
    } else {
      setFile(null);
      setError("Please select a valid CSV file.");
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setError(null);
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/api/upload/', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Upload failed');
      }

      const data = await response.json();
      setSuccess(true);
      if (onUploadSuccess) onUploadSuccess(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="flex flex-col items-center">
      <div 
        className={`w-full border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${file ? 'border-indigo-400 bg-indigo-50' : 'border-gray-300 hover:border-gray-400 bg-gray-50'}`}
        onClick={() => fileInputRef.current?.click()}
      >
        <UploadCloud className={`w-10 h-10 mx-auto mb-2 ${file ? 'text-indigo-500' : 'text-gray-400'}`} />
        <p className="text-sm font-medium text-gray-700">
          {file ? file.name : "Click or drag CSV to upload"}
        </p>
        <p className="text-xs text-gray-500 mt-1">Up to 50MB</p>
        <input 
          type="file" 
          accept=".csv" 
          className="hidden" 
          ref={fileInputRef} 
          onChange={handleFileChange}
        />
      </div>

      {error && (
        <div className="mt-3 text-red-600 text-sm flex items-center w-full bg-red-50 p-2 rounded">
          <AlertCircle className="w-4 h-4 mr-1" />
          {error}
        </div>
      )}

      {success && (
        <div className="mt-3 text-green-600 text-sm flex items-center w-full bg-green-50 p-2 rounded">
          <CheckCircle className="w-4 h-4 mr-1" />
          Upload successful
        </div>
      )}

      <button
        onClick={handleUpload}
        disabled={!file || uploading || success}
        className={`mt-4 w-full py-2 px-4 rounded-md font-medium text-white transition-colors ${!file || uploading || success ? 'bg-indigo-300 cursor-not-allowed' : 'bg-indigo-600 hover:bg-indigo-700 shadow-sm'}`}
      >
        {uploading ? 'Uploading...' : 'Analyze Dataset'}
      </button>
    </div>
  );
}
