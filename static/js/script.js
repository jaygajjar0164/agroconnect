// Mobile Navigation Toggle
document.addEventListener('DOMContentLoaded', function() {
    const navToggle = document.getElementById('nav-toggle');
    const navMenu = document.getElementById('nav-menu');

    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
            navToggle.classList.toggle('active');
        });

        // Close menu when clicking on a link
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', () => {
                navMenu.classList.remove('active');
                navToggle.classList.remove('active');
            });
        });

        // Close menu when clicking outside
        document.addEventListener('click', function(e) {
            if (!navMenu.contains(e.target) && !navToggle.contains(e.target)) {
                navMenu.classList.remove('active');
                navToggle.classList.remove('active');
            }
        });
    }
});

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add loading states to buttons
function addLoadingState(button, text = 'Loading...') {
    const originalText = button.innerHTML;
    button.innerHTML = `<i class="fas fa-spinner fa-spin"></i> ${text}`;
    button.disabled = true;
    
    return function removeLoadingState() {
        button.innerHTML = originalText;
        button.disabled = false;
    };
}

// Form validation helper
function validateForm(form) {
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.style.borderColor = '#e74c3c';
            isValid = false;
        } else {
            field.style.borderColor = '#e0e0e0';
        }
    });
    
    return isValid;
}

// Show notification helper
function showNotification(message, type = 'info', duration = 3000) {
    // Remove existing notifications
    const existingNotifications = document.querySelectorAll('.notification');
    existingNotifications.forEach(notification => notification.remove());
    
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    
    const icon = type === 'success' ? 'check-circle' : 
                 type === 'error' ? 'exclamation-circle' : 
                 type === 'warning' ? 'exclamation-triangle' : 'info-circle';
    
    notification.innerHTML = `
        <i class="fas fa-${icon}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => {
        notification.style.opacity = '1';
        notification.style.transform = 'translateY(0)';
    }, 100);
    
    // Hide notification
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transform = 'translateY(-20px)';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 300);
    }, duration);
}

// Weather page specific functionality
if (document.getElementById('weather-form')) {
    const weatherForm = document.getElementById('weather-form');
    
    weatherForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        if (!validateForm(this)) {
            showNotification('Please fill in all required fields', 'error');
            return;
        }
        
        const submitBtn = this.querySelector('button[type="submit"]');
        const removeLoading = addLoadingState(submitBtn, 'Analyzing...');
        
        // Simulate API call
        setTimeout(() => {
            removeLoading();
            showNotification('Weather prediction completed!', 'success');
        }, 2000);
    });
}

// Chatbot page specific functionality
if (document.getElementById('chat-form')) {
    // Auto-resize textarea
    const messageInput = document.getElementById('message-input');
    if (messageInput) {
        messageInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = this.scrollHeight + 'px';
        });
    }
    
    // Voice input simulation
    const voiceBtn = document.getElementById('voice-btn');
    if (voiceBtn) {
        voiceBtn.addEventListener('click', function() {
            this.style.background = '#4CAF50';
            this.style.transform = 'scale(1.1)';
            
            setTimeout(() => {
                this.style.background = '';
                this.style.transform = '';
            }, 1000);
        });
    }
}

// Market page specific functionality
if (document.querySelector('.alert-form')) {
    const alertForm = document.querySelector('.alert-form');
    
    alertForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        if (!validateForm(this)) {
            showNotification('Please fill in all fields', 'error');
            return;
        }
        
        const formData = new FormData(this);
        const crop = formData.get('crop');
        const targetPrice = formData.get('target_price');
        
        showNotification(`Price alert set for ${crop} at ₹${targetPrice}/quintal`, 'success');
        this.reset();
    });
}

// Community page specific functionality
if (document.getElementById('question-form')) {
    const questionForm = document.getElementById('question-form');
    const questionInput = document.getElementById('question-input');
    const charCount = document.querySelector('.char-count');
    
    // Character counter
    if (questionInput && charCount) {
        questionInput.addEventListener('input', function() {
            const length = this.value.length;
            charCount.textContent = `${length}/500 characters`;
            
            if (length > 500) {
                charCount.style.color = '#e74c3c';
                this.style.borderColor = '#e74c3c';
            } else if (length > 400) {
                charCount.style.color = '#f39c12';
                this.style.borderColor = '#f39c12';
            } else {
                charCount.style.color = '#7f8c8d';
                this.style.borderColor = '#e0e0e0';
            }
        });
    }
    
    // Form submission
    questionForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const question = questionInput.value.trim();
        
        if (!question) {
            showNotification('Please enter a question', 'error');
            return;
        }
        
        if (question.length > 500) {
            showNotification('Question is too long. Please keep it under 500 characters.', 'error');
            return;
        }
        
        const submitBtn = this.querySelector('button[type="submit"]');
        const removeLoading = addLoadingState(submitBtn, 'Posting...');
        
        // Simulate API call
        setTimeout(() => {
            removeLoading();
            showNotification('Question posted successfully!', 'success');
            this.reset();
            charCount.textContent = '0/500 characters';
            charCount.style.color = '#7f8c8d';
            questionInput.style.borderColor = '#e0e0e0';
        }, 1500);
    });
}

// Like button functionality for community page
document.addEventListener('click', function(e) {
    if (e.target.closest('.action-btn')) {
        const btn = e.target.closest('.action-btn');
        const countSpan = btn.querySelector('span');
        const icon = btn.querySelector('i');
        
        if (countSpan) {
            if (icon.classList.contains('fas')) {
                // Unlike
                icon.classList.remove('fas');
                icon.classList.add('far');
                countSpan.textContent = parseInt(countSpan.textContent) - 1;
                btn.style.color = '#7f8c8d';
            } else {
                // Like
                icon.classList.remove('far');
                icon.classList.add('fas');
                countSpan.textContent = parseInt(countSpan.textContent) + 1;
                btn.style.color = '#27ae60';
            }
        }
    }
});

// Quick question buttons for chatbot
document.addEventListener('click', function(e) {
    if (e.target.closest('.quick-btn')) {
        const btn = e.target.closest('.quick-btn');
        const question = btn.dataset.question;
        const messageInput = document.getElementById('message-input');
        
        if (messageInput && question) {
            messageInput.value = question;
            messageInput.focus();
            
            // Trigger form submission
            const chatForm = document.getElementById('chat-form');
            if (chatForm) {
                chatForm.dispatchEvent(new Event('submit'));
            }
        }
    }
});

// Offline mode detection simulation
function simulateOfflineMode() {
    const offlineIndicator = document.getElementById('offline-indicator');
    if (offlineIndicator && Math.random() < 0.2) { // 20% chance
        offlineIndicator.style.display = 'block';
        
        // Hide after some time
        setTimeout(() => {
            offlineIndicator.style.display = 'none';
        }, 10000);
    }
}

// Run offline simulation after page load
setTimeout(simulateOfflineMode, 5000);

// Add animation to cards on scroll
function animateOnScroll() {
    const cards = document.querySelectorAll('.feature-card, .problem-item, .scheme-card, .question-card, .farmer-card');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    });
    
    cards.forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(card);
    });
}

// Initialize animations when DOM is loaded
document.addEventListener('DOMContentLoaded', animateOnScroll);

// Add hover effects to interactive elements
document.addEventListener('DOMContentLoaded', function() {
    const interactiveElements = document.querySelectorAll('.btn, .feature-card, .scheme-card, .question-card, .farmer-card, .crop-card');
    
    interactiveElements.forEach(element => {
        element.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
        });
        
        element.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
});

// Add ripple effect to buttons
document.addEventListener('click', function(e) {
    if (e.target.closest('.btn')) {
        const button = e.target.closest('.btn');
        const ripple = document.createElement('span');
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        ripple.style.width = ripple.style.height = size + 'px';
        ripple.style.left = x + 'px';
        ripple.style.top = y + 'px';
        ripple.classList.add('ripple');
        
        button.appendChild(ripple);
        
        setTimeout(() => {
            ripple.remove();
        }, 600);
    }
});

// Add CSS for ripple effect
const style = document.createElement('style');
style.textContent = `
    .btn {
        position: relative;
        overflow: hidden;
    }
    
    .ripple {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.6);
        transform: scale(0);
        animation: ripple-animation 0.6s linear;
        pointer-events: none;
    }
    
    @keyframes ripple-animation {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Add loading states to all forms
document.addEventListener('submit', function(e) {
    const form = e.target;
    if (form.tagName === 'FORM') {
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn && !submitBtn.disabled) {
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
            submitBtn.disabled = true;
            
            // Re-enable after 3 seconds (for demo purposes)
            setTimeout(() => {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            }, 3000);
        }
    }
});

// Add smooth transitions to all elements
document.addEventListener('DOMContentLoaded', function() {
    const allElements = document.querySelectorAll('*');
    allElements.forEach(element => {
        element.style.transition = 'all 0.3s ease';
    });
});

// Add keyboard navigation support
document.addEventListener('keydown', function(e) {
    // ESC key to close modals or menus
    if (e.key === 'Escape') {
        const navMenu = document.getElementById('nav-menu');
        if (navMenu && navMenu.classList.contains('active')) {
            navMenu.classList.remove('active');
            document.getElementById('nav-toggle').classList.remove('active');
        }
    }
    
    // Enter key to submit forms
    if (e.key === 'Enter' && e.target.tagName === 'INPUT') {
        const form = e.target.closest('form');
        if (form) {
            form.dispatchEvent(new Event('submit'));
        }
    }
});

// Add accessibility improvements
document.addEventListener('DOMContentLoaded', function() {
    // Add ARIA labels to interactive elements
    const buttons = document.querySelectorAll('.btn:not([aria-label])');
    buttons.forEach(button => {
        if (!button.getAttribute('aria-label')) {
            button.setAttribute('aria-label', button.textContent.trim());
        }
    });
    
    // Add focus indicators
    const focusableElements = document.querySelectorAll('button, input, select, textarea, a');
    focusableElements.forEach(element => {
        element.addEventListener('focus', function() {
            this.style.outline = '2px solid #27ae60';
            this.style.outlineOffset = '2px';
        });
        
        element.addEventListener('blur', function() {
            this.style.outline = 'none';
        });
    });
});

// Performance optimization: Lazy load images
document.addEventListener('DOMContentLoaded', function() {
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });
    
    images.forEach(img => imageObserver.observe(img));
});

// Add error handling for failed requests
window.addEventListener('unhandledrejection', function(e) {
    console.error('Unhandled promise rejection:', e.reason);
    showNotification('Something went wrong. Please try again.', 'error');
});

// Add network status detection
window.addEventListener('online', function() {
    showNotification('Connection restored', 'success');
});

window.addEventListener('offline', function() {
    showNotification('You are offline. Some features may not work.', 'warning');
});

// Add service worker registration for offline functionality
if ('serviceWorker' in navigator) {
    window.addEventListener('load', function() {
        navigator.serviceWorker.register('/sw.js')
            .then(function(registration) {
                console.log('ServiceWorker registration successful');
            })
            .catch(function(err) {
                console.log('ServiceWorker registration failed');
            });
    });
}
