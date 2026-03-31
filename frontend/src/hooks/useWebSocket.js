import { useState, useEffect, useRef } from 'react';

const RECONNECT_INTERVAL = 3000;

export function useWebSocket(url) {
  const [data, setData] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const wsRef = useRef(null);

  useEffect(() => {
    let reconnectTimer;

    const connect = () => {
      wsRef.current = new WebSocket(url);

      wsRef.current.onopen = () => {
        setIsConnected(true);
        console.log("WebSocket Connected");
      };

      wsRef.current.onmessage = (event) => {
        try {
          const parsedData = JSON.parse(event.data);
          if (parsedData.type === 'metrics_update') {
            setData(parsedData.data);
          }
        } catch (error) {
          console.error("Failed to parse websocket message", error);
        }
      };

      wsRef.current.onclose = () => {
        if (setIsConnected) setIsConnected(false);
        console.log("WebSocket Disconnected. Reconnecting...");
        reconnectTimer = setTimeout(connect, RECONNECT_INTERVAL);
      };

      wsRef.current.onerror = (error) => {
        console.error("WebSocket Error:", error);
        wsRef.current.close();
      };
    };

    connect();

    return () => {
      clearTimeout(reconnectTimer);
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [url]);

  return { data, isConnected };
}
