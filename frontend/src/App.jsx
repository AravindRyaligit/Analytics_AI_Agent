import React, { useState } from 'react';
import FileUpload from './components/FileUpload';
import ChatWindow from './components/ChatWindow';
import { Database, FileText } from 'lucide-react';

function App() {
  const [datasetId, setDatasetId] = useState(null);
  const [metadata, setMetadata] = useState(null);

  const handleUploadSuccess = (data) => {
    setDatasetId(data.metadata.id);
    setMetadata(data.metadata);
  };

  return (
    <div className="min-h-screen bg-gray-50 text-gray-900 flex flex-col font-sans">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center shadow-sm">
        <Database className="w-6 h-6 text-indigo-600 mr-2" />
        <h1 className="text-xl font-semibold tracking-tight text-gray-800">Analytics AI Agent</h1>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto p-6 grid grid-cols-1 lg:grid-cols-3 gap-6 h-[calc(100vh-73px)]">
        {/* Sidebar / Left Panel */}
        <div className="lg:col-span-1 flex flex-col gap-6 h-full overflow-y-auto">
          {/* Upload Section */}
          <section className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <h2 className="text-lg font-medium mb-4 flex items-center">
              <FileText className="w-5 h-5 mr-2 text-gray-500" />
              Dataset
            </h2>
            <FileUpload onUploadSuccess={handleUploadSuccess} />
          </section>

          {/* Metadata Section */}
          {metadata && (
            <section className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex-1">
              <h3 className="text-md font-medium text-gray-700 mb-3">Dataset Info</h3>
              <div className="space-y-2 text-sm text-gray-600">
                <p><span className="font-medium text-gray-800">File:</span> {metadata.filename}</p>
                <p><span className="font-medium text-gray-800">Rows:</span> {metadata.rows.toLocaleString()}</p>
                <p><span className="font-medium text-gray-800">Columns:</span> {metadata.cols}</p>
              </div>
              <h4 className="text-sm font-medium text-gray-700 mt-4 mb-2">Columns</h4>
              <div className="max-h-64 overflow-y-auto border border-gray-100 rounded p-2 bg-gray-50">
                {metadata.columns.map(col => (
                  <div key={col} className="flex justify-between text-xs py-1 border-b border-gray-100 last:border-0">
                    <span className="font-mono text-gray-700">{col}</span>
                    <span className="text-gray-400">{metadata.dtypes[col]}</span>
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>

        {/* Chat Panel */}
        <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-gray-100 h-full overflow-hidden flex flex-col">
          <ChatWindow datasetId={datasetId} />
        </div>
      </main>
    </div>
  );
}

export default App;
