JAZZMIN_SETTINGS = {
    "theme": "darkly",

    "site_title": "IDOM",
    "site_header": "IDOM",
    "site_logo": "img/logo.png",
    "site_icon": "https://example.com/icon.png",
    "welcome_sign": "Welcome to IDOM Admin",
    "show_sidebar": True,
    "navigation_expanded": True,
    "topmenu_links": [
        {"name": "Dashboard", "url": "admin:index", "new_window": False},
    ],
    "user_menu": [
        {"name": "My Profile", "url": "admin:myapp_profile"},
    ],
    "custom_js": "js/custom.js",
    # "custom_css": "css/custom.css",
    "custom_css": "css/custom_dark.css",
    "default_dashboard": "myapp.admin.CustomDashboard",
    "group_models": True,  # این گزینه برای گروه‌بندی مدل‌ها در منو است
}

JAZZMIN_UI_TWEAKS = {
    "theme": "darkly",
}