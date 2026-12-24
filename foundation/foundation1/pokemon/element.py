from enum import Enum


class Element(Enum):
    GRASS = "草"
    WATER = "水"
    FIRE = "火"
    ICE = "冰"
    ELECTRIC = "电"

    def get_multiplier(self, defender_element: "Element") -> float:
        strong = {
            (Element.GRASS, Element.WATER),
            (Element.FIRE, Element.GRASS),
            (Element.WATER, Element.FIRE),
            (Element.ELECTRIC, Element.WATER),
            (Element.GRASS, Element.ELECTRIC),
            (Element.FIRE, Element.ICE),
            (Element.ICE, Element.ELECTRIC),
        }
        if (self, defender_element) in strong:
            return 2.0
        if (defender_element, self) in strong:
            return 0.5
        return 1.0
