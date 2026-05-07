import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader2, BarChart2, ChevronDown, ChevronRight, Terminal } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

function PlotRenderer({ chartData }) {
  const plotRef = useRef(null);

  useEffect(() => {
    if (plotRef.current && window.Plotly) {
      let plotData = [];
      if (chartData.type === 'bar') {
        plotData = [{ type: 'bar', x: chartData.x_data, y: chartData.y_data, marker: { color: '#4f46e5' } }];
      } else if (chartData.type === 'scatter') {
        plotData = [{ type: 'scatter', mode: 'markers', x: chartData.x_data, y: chartData.y_data, marker: { color: '#4f46e5' } }];
      } else if (chartData.type === 'line') {
        plotData = [{ type: 'scatter', mode: 'lines', x: chartData.x_data, y: chartData.y_data, line: { color: '#4f46e5' } }];
      }

      const layout = {
        autosize: true, 
        margin: { l: 40, r: 20, t: 20, b: 40 },
        xaxis: { title: chartData.x_col },
        yaxis: { title: chartData.y_col }
      };

      window.Plotly.newPlot(plotRef.current, plotData, layout, { responsive: true, displayModeBar: false });
    }
  }, [chartData]);

  return <div ref={plotRef} style={{ width: '100%', height: '300px' }} />;
}

export default function ChatWindow({ datasetId }) {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hello! Please upload a dataset, and then ask me any questions about it. I can compute statistics, filter data, and even draw charts!' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMessage,
          dataset_id: datasetId
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to get response');
      }

      const data = await response.json();
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: data.response,
        thoughts: data.thoughts 
      }]);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${error.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const renderThoughts = (thoughts) => {
    if (!thoughts || thoughts.length === 0) return null;

    return (
      <details className="mb-3 group bg-gray-100 rounded-lg border border-gray-200 overflow-hidden">
        <summary className="cursor-pointer text-xs font-semibold text-gray-500 uppercase tracking-wider flex items-center p-2 bg-gray-50 hover:bg-gray-100 transition-colors list-none">
          <Terminal className="w-4 h-4 mr-1 text-gray-400" />
          Model Thinking & Tools
          <span className="ml-auto flex items-center">
            <ChevronRight className="w-4 h-4 transition-transform group-open:rotate-90" />
          </span>
        </summary>
        <div className="p-3 bg-white text-xs font-mono text-gray-700 max-h-60 overflow-y-auto space-y-3">
          {thoughts.map((t, idx) => (
            <div key={idx} className="border-l-2 border-indigo-400 pl-2">
              <div className="font-bold text-indigo-600 mb-1">Step {t.step}: {t.action}</div>
              {t.thought && (
                <div className="mb-2 text-gray-600 italic border-b border-gray-100 pb-1">
                  "{t.thought}"
                </div>
              )}
              {Object.keys(t.args).length > 0 && (
                <div className="mb-1 text-gray-500">
                  <span className="font-semibold text-gray-600">Args: </span> 
                  {JSON.stringify(t.args)}
                </div>
              )}
              <div className="bg-gray-50 p-1 rounded border border-gray-100 text-gray-600 truncate whitespace-nowrap overflow-hidden">
                <span className="font-semibold text-gray-500">Result: </span>
                {t.result}
              </div>
            </div>
          ))}
        </div>
      </details>
    );
  };

  const renderMessageContent = (content) => {
    try {
      if (typeof content === 'string' && content.includes('"__is_chart": true')) {
        const chartData = JSON.parse(content);
        
        let plotData = [];
        if (chartData.type === 'bar') {
          plotData = [{ type: 'bar', x: chartData.x_data, y: chartData.y_data, marker: { color: '#4f46e5' } }];
        } else if (chartData.type === 'scatter') {
          plotData = [{ type: 'scatter', mode: 'markers', x: chartData.x_data, y: chartData.y_data, marker: { color: '#4f46e5' } }];
        } else if (chartData.type === 'line') {
          plotData = [{ type: 'scatter', mode: 'lines', x: chartData.x_data, y: chartData.y_data, line: { color: '#4f46e5' } }];
        }

        return (
          <div className="w-full overflow-hidden rounded-lg border border-gray-200 bg-white p-2 mt-2">
            <div className="flex items-center text-xs font-semibold text-gray-500 mb-2 uppercase tracking-wider">
              <BarChart2 className="w-4 h-4 mr-1" /> Generated Chart
            </div>
            <PlotRenderer chartData={chartData} />
          </div>
        );
      }
    } catch (e) {
      // Not JSON or failed to parse, render as markdown
    }

    return (
      <div className="prose prose-sm max-w-none dark:prose-invert">
        <ReactMarkdown>{content}</ReactMarkdown>
      </div>
    );
  };

  return (
    <div className="flex flex-col h-full bg-white">
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-100 bg-white z-10 shadow-sm flex items-center justify-between">
        <h2 className="text-lg font-medium text-gray-800 flex items-center">
          <Bot className="w-5 h-5 mr-2 text-indigo-500" />
          Data Analyst
        </h2>
        {datasetId ? (
          <span className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded-full font-medium">Dataset Ready</span>
        ) : (
          <span className="text-xs px-2 py-1 bg-yellow-100 text-yellow-700 rounded-full font-medium">No Dataset Uploaded</span>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg, idx) => (
          <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`flex max-w-[85%] ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
              <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${msg.role === 'user' ? 'bg-indigo-100 ml-3' : 'bg-gray-100 mr-3'}`}>
                {msg.role === 'user' ? <User className="w-5 h-5 text-indigo-600" /> : <Bot className="w-5 h-5 text-gray-600" />}
              </div>
              <div className={`rounded-2xl px-5 py-3 ${msg.role === 'user' ? 'bg-indigo-600 text-white shadow-md' : 'bg-white border border-gray-100 text-gray-800 shadow-sm'} w-full overflow-hidden`}>
                {msg.role === 'assistant' && renderThoughts(msg.thoughts)}
                {renderMessageContent(msg.content)}
              </div>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="flex flex-row">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-100 mr-3 flex items-center justify-center">
                <Bot className="w-5 h-5 text-gray-600" />
              </div>
              <div className="rounded-2xl px-5 py-3 bg-gray-50 border border-gray-100 text-gray-800 shadow-sm flex items-center">
                <Loader2 className="w-5 h-5 text-indigo-500 animate-spin mr-2" />
                Thinking & analyzing...
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <div className="p-4 border-t border-gray-100 bg-white">
        <form onSubmit={handleSend} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask me about the dataset..."
            className="flex-1 border border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className={`px-5 py-3 rounded-xl flex items-center justify-center transition-colors ${!input.trim() || loading ? 'bg-indigo-300 cursor-not-allowed' : 'bg-indigo-600 hover:bg-indigo-700 shadow-md'}`}
          >
            <Send className="w-5 h-5 text-white" />
          </button>
        </form>
      </div>
    </div>
  );
}
