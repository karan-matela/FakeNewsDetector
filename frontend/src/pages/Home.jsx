import NewsForm from "../components/NewsForm";

function Home() {
  return (
    <div className="container mt-5">
      <h1 className="text-center mb-4">
        Fake News Detection System
      </h1>

      <p className="text-center text-muted">
        Detect whether a news article is real or fake using Machine Learning.
      </p>

      <NewsForm />
    </div>
  );
}

export default Home;