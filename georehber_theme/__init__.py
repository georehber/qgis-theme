def classFactory(iface):
    from .plugin import ThemePlugin
    return ThemePlugin(iface)
