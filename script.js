/**
 * Kartik Rupal — Portfolio Interactivity & Mobile Navigation
 * Lightweight, accessible, performant script.
 */

document.addEventListener('DOMContentLoaded', () => {

    // --- 1. MOBILE MENU TOGGLE ---
    const mobileToggle = document.getElementById('mobile-toggle');
    const mobileMenu = document.getElementById('mobile-menu');
    const mobileLinks = document.querySelectorAll('.mobile-nav-link');

    if (mobileToggle && mobileMenu) {
        mobileToggle.addEventListener('click', (e) => {
            e.stopPropagation();
            const isOpen = mobileMenu.classList.contains('open');
            if (isOpen) {
                closeMobileMenu();
            } else {
                openMobileMenu();
            }
        });

        // Close when clicking any menu link
        mobileLinks.forEach(link => {
            link.addEventListener('click', () => {
                closeMobileMenu();
            });
        });

        // Close when clicking anywhere outside
        document.addEventListener('click', (e) => {
            if (!mobileMenu.contains(e.target) && !mobileToggle.contains(e.target)) {
                closeMobileMenu();
            }
        });
    }

    function openMobileMenu() {
        mobileMenu.classList.add('open');
        mobileToggle.classList.add('active');
        mobileToggle.setAttribute('aria-expanded', 'true');
        mobileMenu.setAttribute('aria-hidden', 'false');
    }

    function closeMobileMenu() {
        mobileMenu.classList.remove('open');
        mobileToggle.classList.remove('active');
        mobileToggle.setAttribute('aria-expanded', 'false');
        mobileMenu.setAttribute('aria-hidden', 'true');
    }


    // --- 2. SECTION REVEAL OBSERVER ---
    const sections = document.querySelectorAll('.section-block');
    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.08
    };

    const sectionObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    sections.forEach(sec => sectionObserver.observe(sec));


    // --- 3. SCROLLSPY (DESKTOP NAV HIGHLIGHT) ---
    const desktopNavLinks = document.querySelectorAll('.nav-link');
    const trackedSections = document.querySelectorAll('section[id]');

    function updateActiveNav() {
        const scrollPosition = window.scrollY + 220;

        trackedSections.forEach(section => {
            const top = section.offsetTop;
            const height = section.offsetHeight;
            const id = section.getAttribute('id');

            if (scrollPosition >= top && scrollPosition < top + height) {
                desktopNavLinks.forEach(link => {
                    link.classList.remove('active');
                    if (link.getAttribute('href') === `#${id}`) {
                        link.classList.add('active');
                    }
                });
            }
        });
    }

    window.addEventListener('scroll', updateActiveNav, { passive: true });
    updateActiveNav();


    // --- 4. COPY EMAIL TO CLIPBOARD WITH FEEDBACK ---
    const copyBtn = document.getElementById('copy-email-btn');
    const copyText = document.getElementById('copy-text');
    const copyIcon = document.getElementById('copy-icon');
    const emailToCopy = 'kartik.kr20171215@gmail.com';

    if (copyBtn) {
        copyBtn.addEventListener('click', async () => {
            try {
                if (navigator.clipboard && window.isSecureContext) {
                    await navigator.clipboard.writeText(emailToCopy);
                } else {
                    const tempInput = document.createElement('textarea');
                    tempInput.value = emailToCopy;
                    tempInput.style.position = 'fixed';
                    tempInput.style.opacity = '0';
                    document.body.appendChild(tempInput);
                    tempInput.focus();
                    tempInput.select();
                    document.execCommand('copy');
                    document.body.removeChild(tempInput);
                }

                // Success visual state
                copyBtn.classList.add('copied');
                copyText.textContent = 'Copied!';
                copyIcon.className = 'fas fa-check';

                setTimeout(() => {
                    copyBtn.classList.remove('copied');
                    copyText.textContent = 'Copy';
                    copyIcon.className = 'far fa-copy';
                }, 2200);
            } catch (err) {
                console.error('Failed to copy: ', err);
            }
        });
    }


    // --- 5. TYPING ANIMATION ---
    const typedTextSpan = document.querySelector(".typed-text");
    const cursorSpan = document.querySelector(".typed-cursor");
    const textArray = [
        "Deep Neural Networks",
        "Machine Learning Pipelines",
        "Applied AI Solutions",
        "Computational Systems",
        "NLP & Computer Vision"
    ];
    
    const typingDelay = 75;
    const erasingDelay = 35;
    const newTextDelay = 2200;
    let textArrayIndex = 0;
    let charIndex = 0;

    function type() {
        if (!typedTextSpan) return;
        if (charIndex < textArray[textArrayIndex].length) {
            typedTextSpan.textContent += textArray[textArrayIndex].charAt(charIndex);
            charIndex++;
            setTimeout(type, typingDelay);
        } else {
            setTimeout(erase, newTextDelay);
        }
    }

    function erase() {
        if (!typedTextSpan) return;
        if (charIndex > 0) {
            typedTextSpan.textContent = textArray[textArrayIndex].substring(0, charIndex - 1);
            charIndex--;
            setTimeout(erase, erasingDelay);
        } else {
            textArrayIndex++;
            if (textArrayIndex >= textArray.length) textArrayIndex = 0;
            setTimeout(type, typingDelay + 400);
        }
    }

    if (typedTextSpan && cursorSpan) {
        setTimeout(type, 1000);
    }

});
