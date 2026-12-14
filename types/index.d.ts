// State the mod keeps in `$.state`, so a hot reload or a plugin update does not drop the dialog.
declare module 'claude-code' {
  interface PluginState {
    'cc-dialog': {
      /** Whether read-aloud is on, temporarily muted, and the language chosen with /dialog. */
      saved: Shaped<{ isOn: boolean; isMuted: boolean; lang: 'pl' | 'en' | 'auto' }>
    }
  }
}
