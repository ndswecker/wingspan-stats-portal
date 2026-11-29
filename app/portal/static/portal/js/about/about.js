document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.querySelector(".about-sidebar");

    const navigation = document.getElementById(
        "aboutSidebarNavigation"
    );

    if (!sidebar || !navigation) {
        return;
    }

    // Bootstrap's lg breakpoint
    const mobileBreakpoint = window.matchMedia(
        "(max-width: 991.98px)"
    );

    function closeMobileNavigation() {

        // Do not collapse the desktop sidebar
        if (!mobileBreakpoint.matches) {
            return;
        }

        const collapse = bootstrap.Collapse.getOrCreateInstance(
            navigation,
            { toggle: false }
        );

        collapse.hide();
    }

    // Close when clicking outside the sidebar
    document.addEventListener("click", function (event) {

        if (!sidebar.contains(event.target)) {
            closeMobileNavigation();
        }

    });

    // Close when selecting a navigation link
    navigation.addEventListener("click", function (event) {

        if (event.target.closest("a.nav-link")) {
            closeMobileNavigation();
        }

    });

});