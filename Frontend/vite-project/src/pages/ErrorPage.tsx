import { useRouteError, isRouteErrorResponse } from 'react-router-dom';

function ErrorPage() {
    const error = useRouteError();
    console.error(error);

    let errorMessage: string | undefined;
    let errorStatus: number | undefined;

    if (isRouteErrorResponse(error)){
        errorMessage = error.statusText;
        errorStatus = error.status;
    }

    return (
        <div id="error-page">
            <p>Cannot find page</p>
            <p>Status: {errorStatus}</p>
            <p>Message: {errorMessage}</p>
        </div>
    )
}
export default ErrorPage;