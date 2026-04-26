// Type declarations for SCSS CSS Modules
declare module '*.module.scss' {
  const classes: Record<string, string>;
  export default classes;
}

// Type declaration for direct SCSS imports (side-effect only)
declare module '*.scss' {
  const content: never;
  export default content;
}
