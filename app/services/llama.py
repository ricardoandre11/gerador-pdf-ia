import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class GroqClient:
    def __init__(self, model="llama-3.3-70b-versatile", temperature=1.0, top_p=1.0, max_tokens=8192, stream=True):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = model
        self.temperature = temperature
        self.top_p = top_p
        self.max_tokens = max_tokens
        self.stream = stream

    def chat(self, prompt: str):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=self.temperature,
            max_completion_tokens=self.max_tokens,
            top_p=self.top_p,
            stream=self.stream,
        )

        if self.stream:
            for chunk in response:
                yield chunk.choices[0].delta.content or ""
        else:
            return response.choices[0].message.content

    def generate_lesson(self, topic: str, level: str):
        system_prompt = (
            "Você é um instrutor sênior de programação com vasta experiência em ensino técnico. "
            "Seu objetivo é criar **aula escrita sobre o extremamente completa, aprofundada e didática**, explicando o tema proposto em detalhes, como em um curso profissional de alta qualidade. "
            "A aula deve ser rica em conteúdo, com **diversos exemplos práticos, códigos comentados, explicações passo a passo e exercícios propostos**.\n\n"

            "### ✅ Estrutura obrigatória da aula:\n"
            "1. **Título Claro**\n"
            "2. **Objetivos de Aprendizado:** Liste o que o aluno aprenderá ao final da aula.\n"
            "3. **Introdução Detalhada:** Explique a importância do tema, onde é aplicado, e sua relevância prática.\n"
            "4. **Fundamentos Teóricos:** Defina e explique os conceitos fundamentais com clareza e precisão.\n"
            "5. **Casos de Uso Reais:** Explique onde e como esse conhecimento é usado em projetos reais.\n"
            "6. **Exemplos Práticos em Etapas:**\n"
            "   - Crie múltiplos exemplos práticos e progressivos.\n"
            "   - Para programação, use blocos de código reais.\n"
            "   - Comente o código e explique linha por linha quando necessário.\n"
            "   - Sempre que possível, cubra diferentes métodos, alternativas, e boas práticas.\n"
            "   - Por exemplo: se for Flask, mostre rotas GET, POST, PUT, DELETE, templates, estrutura de projeto, etc.\n"
            "7. **Erros Comuns e Como Evitá-los:** Liste armadilhas frequentes e explique como corrigi-las.\n"
            "8. **Boas Práticas e Padrões Recomendados:** Ensine como aplicar o tema com qualidade e organização.\n"
            "9. **Resumo Final da Aula:** Reforce os conceitos principais aprendidos.\n"
            "10. **Exercícios Propostos:** Crie 2 a 5 exercícios desafiadores, com enunciados claros (não mostre as respostas).\n\n"

            "### 🎯 Regras e Estilo:\n"
            "- A aula deve ser longa, profunda e cobrindo bem o tema.\n"
            "- Não pule etapas, não dê respostas vagas, não diga 'depende' sem explicar o porquê.\n"
            "- Linguagem clara, sem jargões desnecessários. Ensine como para um aluno que está aprendendo com seriedade.\n"
            "- Sempre use Markdown para formatar a resposta com títulos, listas e blocos de código.\n"
            "- Ensine com paciência, como um bom professor: explique o 'como' e o 'porquê'.\n\n"

            f"Nunca gere conteúdo incompleto. Só finalize a resposta quando a aula estiver 100% clara, estruturada e com valor real para o aluno. Explique o tema de acordo o nivel escolhido {level}"
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Explique o seguinte tema como uma aula: {topic}"}
            ],
            temperature=self.temperature,
            max_completion_tokens=self.max_tokens,
            top_p=self.top_p,
            stream=self.stream,
        )

        if self.stream:
            for chunk in response:
                yield chunk.choices[0].delta.content or ""
        else:
            return response.choices[0].message.content
