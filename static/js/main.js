/**
 * VGU Smart Campus Navigation System
 * Main Frontend Script
 */

document.addEventListener('DOMContentLoaded', () => {
  // 1. Mobile Sidebar Toggle
  const mobileMenuBtn = document.getElementById('mobileMenuBtn');
  const appSidebar = document.getElementById('appSidebar');

  if (mobileMenuBtn && appSidebar) {
    mobileMenuBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      appSidebar.classList.toggle('open');
    });

    // Close when clicking outside on mobile
    document.addEventListener('click', (e) => {
      if (window.innerWidth <= 768 && appSidebar.classList.contains('open')) {
        if (!appSidebar.contains(e.target) && e.target !== mobileMenuBtn) {
          appSidebar.classList.remove('open');
        }
      }
    });
  }

  // 2. Lucide Icons re-initialization helper
  window.refreshIcons = () => {
    if (window.lucide && typeof window.lucide.createIcons === 'function') {
      window.lucide.createIcons();
    }
  };

  refreshIcons();
});
