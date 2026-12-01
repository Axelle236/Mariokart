class RoadTile:
    """
    Représente une case du circuit.

    Chaque case possède une position, un type de terrain
    et éventuellement un bloc spécial.
    """

    def __init__(
        self,
        col: int,
        row: int,
        kind: str,
        block: str | None = None
    ) -> None:

        self.col = col
        self.row = row
        self.kind = kind
        self.block = block