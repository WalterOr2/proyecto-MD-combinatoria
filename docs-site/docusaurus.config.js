// Configuración mínima del manual (Docusaurus).
module.exports = {
  title: "Manual: Generador de contraseñas",
  tagline: "Matemática Discreta I · ESPOCH",
  url: "http://localhost",
  baseUrl: "/",
  onBrokenLinks: "throw",
  i18n: { defaultLocale: "es", locales: ["es"] },
  presets: [
    [
      "classic",
      {
        docs: { routeBasePath: "/", sidebarPath: require.resolve("./sidebars.js") },
        blog: false,
        theme: { customCss: require.resolve("./src/css/custom.css") },
      },
    ],
  ],
  themeConfig: {
    colorMode: { defaultMode: "dark" },
    navbar: { title: "Manual del generador de contraseñas" },
  },
};
