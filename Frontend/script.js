async function askAI() {
    const question = document.getElementById('question').value.trim();
    if (!question) return alert('Enter a question!');

    const responseEl = document.getElementById('response');
    responseEl.classList.remove('hidden');
    responseEl.scrollIntoView({ behavior: 'smooth' });

    document.getElementById('answer').textContent = 'Generating...';
    document.getElementById('confidence-text').textContent = '';

    try {
        const res = await fetch('http://localhost:5000/ask', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question })
        });
        const data = await res.json();

        document.getElementById('answer').textContent = data.answer;
        const trust = data.trust;
        document.getElementById('confidence-fill').style.width = trust.confidence + '%';
        document.getElementById('confidence-text').textContent = trust.confidence + '%';
        const riskEl = document.getElementById('risk');
        riskEl.textContent = 'Risk: ' + trust.risk.toUpperCase();
        riskEl.className = 'risk ' + trust.risk;

        // Display accuracy and completeness scores if available
        if (trust.accuracy_score !== undefined) {
            document.getElementById('accuracy-score').textContent = trust.accuracy_score + '%';
        } else {
            document.getElementById('accuracy-score').textContent = 'N/A';
        }

        if (trust.completeness_score !== undefined) {
            document.getElementById('completeness-score').textContent = trust.completeness_score + '%';
        } else {
            document.getElementById('completeness-score').textContent = 'N/A';
        }

        document.getElementById('explanation').textContent = trust.explanation || 'No explanation provided.';

        const flagsEl = document.getElementById('flags');
        if (trust.flags && trust.flags.length) {
            flagsEl.innerHTML = '<strong>Flags:</strong> ' + trust.flags.join(', ');
        } else {
            flagsEl.textContent = 'No flags detected.';
        }
    } catch (err) {
        document.getElementById('answer').textContent = 'Error: ' + err.message + '\nMake sure backend is running on localhost:5000';
    }
}

// Enter key support
document.getElementById('question').addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && e.ctrlKey) askAI();
});
javascript