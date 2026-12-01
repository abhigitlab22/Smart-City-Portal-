def get_current_location():
    """Best-effort IP geolocation with the same fallback approach as the report."""
    try:
        import geocoder
        result = geocoder.ip("me")
        if result.ok and result.latlng:
            lat, lon = result.latlng
            try:
                reverse = geocoder.osm([lat, lon], method="reverse")
                address = getattr(reverse, "address", None) or "Bangalore"
            except Exception:
                address = "Bangalore"
            return f"{address} ({lat:.5f}, {lon:.5f})"
    except Exception as exc:
        print(f"Location detection unavailable: {exc}")
    return "Bangalore (Fallback)"
