const express = require('express');
const axios = require('axios');
const cors = require('cors');

const app = express();
app.use(cors());
app.use(express.json());

// Endpoint to process PDFs
app.post('/process_pdfs', async (req, res) => {
    try {
        const response = await axios.post('http://localhost:5000/process_pdfs', {
            directoryName: req.body.directoryName
        });
        res.status(200).json(response.data);
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Failed to process PDFs' });
    }
});

// Endpoint to retrieve documents
app.post('/retrieve', async (req, res) => {
    try {
        const response = await axios.post('http://localhost:5000/retrieve', {
            query: req.body.query,
            top_k: req.body.top_k || 10
        });
        res.status(200).json(response.data);
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Failed to retrieve documents' });
    }
});

const PORT = process.env.PORT || 4001;
app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});