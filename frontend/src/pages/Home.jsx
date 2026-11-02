import NewsForm from "../components/NewsForm";

function Home() {
  return (
    <main className="home-page">
      <h1 className="home-title">
        Fake News Detection System
      </h1>

      <p className="home-description">
        Helping users identify potential misinformation through AI analysis and fact-check evidence.
      </p>

      <NewsForm />
    </main>
  );
}

export default Home;