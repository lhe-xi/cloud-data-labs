def accept(event_id, seen):
    if event_id in seen:
        return False
    seen.add(event_id)
    return True
