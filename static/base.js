function themeApp() {
  return {
    theme: 'dim',

    initTheme() {
      this.theme = localStorage.getItem('theme') || 'dim'
      document.documentElement.setAttribute('data-theme', this.theme)
    },

    setTheme(name) {
      this.theme = name
      document.documentElement.setAttribute('data-theme', name)
      localStorage.setItem('theme', name)
    }
  }
}

