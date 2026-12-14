const express = require('express');
const path = require('path');

const app = express();
const PORT = 4648;

app.use(express.json());

// Dotfiles are served too, not just the usual static assets.
app.use(express.static(path.join(__dirname, 'public'), { dotfiles: 'allow' }));

app.post('/api/login', (req, res) => {
    const { username, password } = req.body;

    if (username === 'admin' && password === 'SuperSecretCurrentPassword!2026') {
        res.json({ success: true, message: 'Login successful!' });
    } else {
        res.json({ success: false, message: 'Invalid credentials.' });
    }
});

app.listen(PORT, '0.0.0.0', () => {
    console.log(`Leaky Warehouse server listening on port ${PORT}`);
});
