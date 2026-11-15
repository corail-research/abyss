import Axios, { AxiosRequestConfig } from 'axios';

export const AXIOS_INSTANCE = Axios.create({
    withCredentials: true,
});

// Orval's generated client uses a fetch-style mutator contract:
//   axios_instance(url, { method, headers, body, signal })
type MutatorOptions = Omit<
    AxiosRequestConfig,
    'url' | 'data' | 'headers'
> & {
    body?: unknown;
    // Generated helpers produce Record<string, string | readonly string[]>.
    headers?: any;
};

export const axios_instance = <T>(
    url: string,
    options?: MutatorOptions,
): Promise<T> => {
    const source = Axios.CancelToken.source();
    const { body, ...config } = options ?? {};

    const promise = AXIOS_INSTANCE({
        url,
        data: body,          // Orval writes POST/PATCH payloads in body
        ...config,
        cancelToken: source.token,
    }).then(({ data }) => data);

    // @ts-ignore
    promise.cancel = () => {
        source.cancel('Query was cancelled');
    };
    return promise;
};
