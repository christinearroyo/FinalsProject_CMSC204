from .navigation import campus_buildings

class CampusAI:
    def __init__(self):
        self.buildings = campus_buildings

    def find_buildings(self, text):
        text = text.lower()
        matches = []
        for building in self.buildings:
            if building.lower() in text:
                matches.append(building)
        return matches

    def process_question(self, question):
        matches = self.find_buildings(question)
        if len(matches) >= 2:
            return {"type": "route", "start": matches[0], "end": matches[1]}
        elif len(matches) == 1:
            return {"type": "location", "place": matches[0]}
        else:
            return {"type": "unknown"}