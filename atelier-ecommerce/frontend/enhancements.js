// Presentation enhancements: searchable catalog controls and distinct product photography.
const atelierImages = {
  'Studio ANC Wireless Headphones': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=85',
  'CNC Aluminum Mechanical Keyboard': 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=900&q=85',
  'Architectural Brass Task Lamp': 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=900&q=85',
  'Ballistic Nylon Commuter Backpack': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=900&q=85',
  'Pour-Over Precision Coffee Kettle': 'https://images.unsplash.com/photo-1517705008128-361805f42e86?auto=format&fit=crop&w=900&q=85',
  'MagSafe Walnut & Brass Charging Stand': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=900&q=85',
  'Merino Wool Everyday Overshirt': 'https://images.unsplash.com/photo-1598033129183-c4f50c736f10?auto=format&fit=crop&w=900&q=85',
  'Double-Walled Titanium Travel Tumbler': 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=900&q=85',
  'Atelier Pocket Notebook': 'https://images.unsplash.com/photo-1544816155-12df9643f363?auto=format&fit=crop&w=900&q=85',
  'Linen Cable Tie': 'https://images.unsplash.com/photo-1494438639946-1ebd1d20bf85?auto=format&fit=crop&w=900&q=85'
};

function applyAtelierImages(root=document) {
  root.querySelectorAll('img[alt]').forEach(img => {
    const image = atelierImages[img.alt];
    if (image) img.src = image;
  });
}

const searchInput = document.getElementById('search');
const searchClear = document.getElementById('searchClear');
function updateSearchClear() {
  searchClear.classList.toggle('hidden', !searchInput.value);
}
searchInput.addEventListener('input', updateSearchClear);
searchClear.addEventListener('click', () => {
  searchInput.value = '';
  searchInput.dispatchEvent(new Event('input', {bubbles:true}));
  searchInput.focus();
  updateSearchClear();
});

applyAtelierImages();
new MutationObserver(mutations => mutations.forEach(m => m.addedNodes.forEach(node => {
  if (node.nodeType === 1) applyAtelierImages(node);
}))).observe(document.body, {childList:true, subtree:true});
