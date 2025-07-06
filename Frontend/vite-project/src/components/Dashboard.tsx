import { useAuth } from "../context/AuthContext.tsx";
import { Link } from "react-router-dom";

const Dashboard: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="container mx-auto px-4 py-8">
      {user ? (
        <h1 className="text-2xl font-bold">
          Welcome to your Dashboard, {user.email}!
        </h1>
      ) : (
        <>
          <h1 className="text-2xl font-bold">
            Please{" "}
            <Link
              className="text-blue-600 hover:text-blue-800 underline transition-colors duration-200 ease-in-out"
              to="/login"
            >
              log in
            </Link>{" "}
            to access your Dashboard.
          </h1>
        </>
      )}
    </div>
  );
};

export default Dashboard;
