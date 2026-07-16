const form = document.getElementById('survey-form');
const messageBox = document.getElementById('form-message');

if (form) {
  form.addEventListener('submit', async (event) => {
    event.preventDefault();

    const formData = new FormData(form);
    const payload = Object.fromEntries(formData.entries());

    try {
      const response = await fetch('/api/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const result = await response.json();
      messageBox.textContent = result.message || 'Thanks for signing up!';
      messageBox.style.display = 'block';
      form.reset();
    } catch (error) {
      messageBox.textContent = 'There was a problem saving your response.';
      messageBox.style.display = 'block';
    }
  });
}
