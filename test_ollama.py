"""Optional manual Ollama experiment; not part of the application test suite."""


def main():
    from langchain_community.llms import Ollama
    response = Ollama(model="llama3.2:1b").invoke("Explain CAP theorem in simple terms")
    print(response)


if __name__ == "__main__":
    main()
