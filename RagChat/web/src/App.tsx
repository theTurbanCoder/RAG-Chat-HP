import React, { useState } from 'react';
import axios from 'axios';


function App() {
    const [query, setQuery] = useState('');
    const [response, setResponse] = useState('');

    const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
        e.preventDefault();
        // const formattedQuery = formatQuery(query);
        try {
            const result = await axios.post('http://localhost:4001/retrieve', { query: query });
            setResponse(result.data.data);
        } catch (error) {
            console.error(error);
        }
    };

    return (
        <div style={{ padding: '20px' }}>
            <h1>RAG Chat</h1>
            <form onSubmit={handleSubmit}>
                <input
                    type="text"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Type your query here..."
                    required
                />
                <button type="submit">Send</button>
            </form>
            {response && (
                <div style={{ marginTop: '20px' }}>
                    <h3>Response:</h3>
                    <p>{response}</p>
                </div>
            )}
        </div>
    );
}

export default App;