import pytest
from unittest.mock import patch, MagicMock
from src.vectordb.embeddings import embed_text, embed_texts


class TestEmbeddings:
    @patch("src.vectordb.embeddings.get_embedding_model")
    def test_embed_text_returns_list(self, mock_get_model):
        """embed_text should return a list of floats."""
        mock_model = MagicMock()
        mock_model.encode.return_value = MagicMock(tolist=lambda: [0.1, 0.2, 0.3])
        mock_get_model.return_value = mock_model

        result = embed_text("hello world")
        assert isinstance(result, list)
        mock_model.encode.assert_called_once_with("hello world", convert_to_numpy=True)

    @patch("src.vectordb.embeddings.get_embedding_model")
    def test_embed_texts_batch(self, mock_get_model):
        """embed_texts should handle multiple texts."""
        mock_model = MagicMock()
        mock_model.encode.return_value = MagicMock(tolist=lambda: [[0.1], [0.2]])
        mock_get_model.return_value = mock_model

        result = embed_texts(["text1", "text2"])
        assert isinstance(result, list)
        assert mock_model.encode.call_args[1]["batch_size"] == 32
