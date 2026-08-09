function updateYear() {
  const year = document.getElementById('year');
  if (year) {
    year.textContent = new Date().getFullYear();
  }
}

function addPulseHover(selector) {
  document.querySelectorAll(selector).forEach((element) => {
    element.addEventListener('mouseenter', () => {
      element.classList.add('pulse');
    });
    element.addEventListener('animationend', () => {
      element.classList.remove('pulse');
    });
  });
}

function initInteractiveUI() {
  updateYear();
  addPulseHover('.btn');
  handleContactForm();
}

document.addEventListener('DOMContentLoaded', initInteractiveUI);

async function handleContactForm() {
  const form = document.getElementById('contact-form');
  if (!form) return;
  const status = document.getElementById('contact-status');
  const contactApiUrl = window.CONTACT_API_URL || '/api/contact';

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(form);
    const payload = {
      name: formData.get('name'),
      email: formData.get('email'),
      message: formData.get('message'),
    };

    status.textContent = 'Sending...';

    try {
      const res = await fetch(contactApiUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const json = await res.json();
      if (res.ok && json.success) {
        status.textContent = 'Message sent — thank you!';
        form.reset();
      } else {
        status.textContent = json.error || 'Failed to send message.';
      }
    } catch (err) {
      status.textContent = 'Network error — try again later.';
    }
    setTimeout(() => (status.textContent = ''), 4000);
  });
}
