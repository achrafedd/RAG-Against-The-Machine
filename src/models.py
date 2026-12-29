from pydantic import BaseModel, ConfigDict, Field, model_validator


class Document(BaseModel):
    model_config = ConfigDict(extra="forbid")

    file_path: str = Field(min_length=1)
    content: str


class Chunk(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    file_path: str = Field(min_length=1)
    content: str = Field(min_length=1, max_length=2000)
    first_character_index: int = Field(ge=0)
    last_character_index: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_chunk(self) -> "Chunk":
        expected = self.first_character_index + len(self.content)
        if self.last_character_index != expected:
            raise ValueError(
                f"Expected end index {expected}, got {self.last_character_index}"
            )

        return self
