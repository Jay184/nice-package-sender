import base64
from dataclasses import dataclass


MAX_PIECE = 4 * 1024 * 1024 * 1024


@dataclass
class PkgPiece:
    url: str
    fileOffset: int
    fileSize: int
    hashValue: str = "0000000000000000000000000000000000000000"


@dataclass
class PKGManifest:
    originalFileSize: int
    packageDigest: str | None
    numberOfSplitFiles: int
    pieces: list[PkgPiece]

    @classmethod
    def build(cls, file_url: str, header_digest: str, base_url: str, size: int, max_piece: int = MAX_PIECE):
        pieces = []

        encoded = base64.urlsafe_b64encode(file_url.encode()).decode()

        offset = 0
        remaining = size

        while remaining > 0:
            chunk = min(remaining, max_piece)

            pieces.append(PkgPiece(
                fileOffset=offset,
                fileSize=chunk,
                url=f"{base_url}/split/?b64={encoded}&offset={offset}&size={chunk}"
            ))

            offset += chunk
            remaining -= chunk

        return cls(
            originalFileSize=size,
            packageDigest=header_digest,
            numberOfSplitFiles=len(pieces),
            pieces=pieces
        )
