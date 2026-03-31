import React, { useState } from 'react';
import Papa from 'papaparse';
import { UploadCloud, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';

export default function DataIngester({ apiUrl = "http://localhost:8000/api/events/ingest/batch" }) {
  const [status, setStatus] = useState("idle"); // idle, loading, success, error
  const [message, setMessage] = useState("");

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setStatus("loading");
    setMessage("Parsing file...");

    const fileExt = file.name.split('.').pop().toLowerCase();

    if (fileExt === 'json') {
      const reader = new FileReader();
      reader.onload = (event) => {
        try {
          const jsonData = JSON.parse(event.target.result);
          sendDataToAPI(Array.isArray(jsonData) ? jsonData : [jsonData]);
        } catch (err) {
          setStatus("error");
          setMessage("Invalid JSON format");
        }
      };
      reader.readAsText(file);
    } else if (fileExt === 'csv') {
      Papa.parse(file, {
        header: true,
        dynamicTyping: true,
        skipEmptyLines: true,
        complete: (results) => {
          if (results.errors.length > 0) {
            setStatus("error");
            setMessage("CSV Parsing errors found.");
            console.error(results.errors);
            return;
          }
          sendDataToAPI(results.data);
        },
        error: (err) => {
          setStatus("error");
          setMessage(err.message);
        }
      });
    } else {
      setStatus("error");
      setMessage("Unsupported file type. Use .csv or .json");
    }
  };

  const sendDataToAPI = async (dataArray) => {
    setMessage(`Uploading ${dataArray.length} records...`);
    
    // Safety check for massive files
    const batchData = dataArray.slice(0, 1000); // Max 1000 per upload for local constraints
    if (dataArray.length > 1000) {
      console.warn("Truncating payload to 1000 rows for safe batching.");
    }

    try {
      const resp = await fetch(apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(batchData),
      });

      if (resp.ok) {
        setStatus("success");
        setMessage(`Successfully ingested ${batchData.length} events!`);
        setTimeout(() => setStatus("idle"), 5000);
      } else {
        setStatus("error");
        setMessage(`API Error: ${resp.statusText}`);
      }
    } catch (err) {
      setStatus("error");
      setMessage("Failed to reach API.");
    }
  };

  return (
    <div className="glass-panel p-6 flex flex-col h-full relative cursor-pointer group transition-all hover:bg-space-700/60">
      <input 
        type="file" 
        accept=".csv,.json"
        onChange={handleFileUpload}
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" 
      />
      
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-slate-400 font-medium text-sm tracking-widest uppercase flex items-center gap-2">
          <UploadCloud size={18} /> Data Ingester
        </h3>
      </div>
      
      <div className="flex-1 flex flex-col items-center justify-center text-center mt-4">
        {status === "idle" && (
          <>
            <UploadCloud size={32} className="text-neon-cyan mb-3 group-hover:scale-110 transition-transform" />
            <p className="text-sm text-slate-300 font-medium">Click or Drag & Drop File</p>
            <p className="text-xs text-slate-500 mt-1">Accepts .CSV and .JSON (Max 1k rows)</p>
            <p className="text-xs text-neon-cyan/50 mt-4 italic group-hover:text-neon-cyan">Simulate historical batch loads</p>
          </>
        )}
        
        {status === "loading" && (
          <>
            <Loader2 size={32} className="text-neon-violet mb-3 animate-spin" />
            <p className="text-sm text-neon-violet font-medium">{message}</p>
          </>
        )}

        {status === "success" && (
          <>
            <CheckCircle size={32} className="text-neon-green mb-3" />
            <p className="text-sm text-neon-green font-medium">{message}</p>
          </>
        )}

        {status === "error" && (
          <>
            <AlertCircle size={32} className="text-neon-red mb-3" />
            <p className="text-sm text-neon-red font-medium">{message}</p>
          </>
        )}
      </div>
    </div>
  );
}
