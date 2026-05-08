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
        question = question.lower()

        matches = self.find_buildings(question)

        # ================= ROUTE MODE =================
        if len(matches) >= 2:
            start = matches[0]
            end = matches[1]

            return {
                "type": "route",
                "start": start,
                "end": end
            }

        # ================= LOCATION MODE =================
        elif len(matches) == 1:
            place = matches[0]

            return {
                "type": "location",
                "place": place
            }

        # ================= SMART RESPONSES =================
        elif "hello" in question or "hi" in question:
            return {
                "type": "text",
                "response": "Hello! I'm Manuel. I can help you navigate campus or find buildings."
            }

        elif "help" in question:
            return {
                "type": "text",
                "response": "Try asking me like: 'route from CCS to Library' or 'where is Engineering'."
            }

        else:
            return {
                "type": "text",
                "response": "I didn't understand that. Try mentioning two buildings or ask for a location."
            }