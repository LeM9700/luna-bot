"""chat-service must refuse to start without its own service token."""
import main


def test_chat_service_refuses_empty_token():
    try:
        main._assert_chat_service_token_configured("")
        assert False, "expected RuntimeError for an empty CHAT_SERVICE_TOKEN"
    except RuntimeError:
        pass


def test_chat_service_accepts_a_real_token():
    # Should not raise.
    main._assert_chat_service_token_configured("a-real-token")
