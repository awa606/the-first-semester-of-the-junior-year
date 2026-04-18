const { defineConfig } = require("vite");

const repoName = "the-first-semester-of-the-junior-year";

module.exports = defineConfig({
  // GitHub Pages project sites are served from /<repo-name>/.
  base: process.env.GITHUB_PAGES === "true" ? `/${repoName}/` : "/",
});
