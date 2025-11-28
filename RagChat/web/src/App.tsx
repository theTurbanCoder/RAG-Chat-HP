import React, { useState } from 'react';
import axios from 'axios';
import './App.css'; // Ensure you have an App.css file for styling

function App() {
    const [messages, setMessages] = useState<Array<any>>([]);
    const [query, setQuery] = useState('');

    const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
        e.preventDefault();
        if (!query.trim()) return; // Prevent empty messages

        // Add user message to the chat
        setMessages([...messages, { text: query, from: 'user', timestamp: new Date() }]);

        try {
            const result = await axios.post('http://localhost:4001/retrieve', { query: query });
            setMessages(prevMessages => [...prevMessages, { text: result.data.data, from: 'server', timestamp: new Date() }]);
            setQuery('');
        } catch (error) {
            console.error(error);
            setMessages(prevMessages => [...prevMessages, { text: 'Error fetching response', from: 'server', timestamp: new Date() }]);
        }
    };

    return (
        <div className="chat-container">
            <h1>RAG Chat</h1>
            <div className="message-list" id="messageList">
                {messages.map((message, index) => (
                    <div style={{display:'flex', flexDirection:'column', alignItems:"end", justifyContent:'end'}}>
                      <div key={index} className={`message ${message.from}`}>
                      <span>{message.text}</span>
                  </div>
                  <div style={{marginTop:'-10px'}} className="timestamp">{new Date(message.timestamp).toLocaleTimeString()}</div></div>
                ))}
            </div>
            <form onSubmit={handleSubmit} className="input-form">
                <input
                    type="text"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Type your message here..."
                    required
                />
                <button type="submit">Send</button>
            </form>
        </div>
    );
}

export default App;