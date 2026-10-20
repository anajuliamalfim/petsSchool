<script setup>
import { ref } from 'vue';
import { RouterLink, useRouter } from 'vue-router';

const API_URL = 'http://localhost:3000';
const router = useRouter();

const form = ref({
  nome: '',
  telefone: '',
  cpfCnpj: '',
  email: '',
  nascimento: '',
  cep: '',
  endereco: '',
  cidade: '',
  estado: '',
});

const erro = ref('');
const salvando = ref(false);
const tentouSalvar = ref(false);
const tocados = ref({
  nome: false,
  telefone: false,
});

function formatarTelefone(valor) {
  const d = valor.replace(/\D/g, '').slice(0, 11);

  if (!d) return '';
  if (d.length <= 2) return `(${d}`;
  if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;

  if (d.length <= 10) {
    return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
  }

  return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
}

function formatarCpfCnpj(valor) {
  const d = valor.replace(/\D/g, '').slice(0, 14);

  if (d.length <= 11) {
    let resultado = d;

    if (d.length > 3) {
      resultado = resultado.replace(/^(\d{3})(\d)/, '$1.$2');
    }
    if (d.length > 6) {
      resultado = resultado.replace(/^(\d{3}\.\d{3})(\d)/, '$1.$2');
    }
    if (d.length > 9) {
      resultado = resultado.replace(
        /^(\d{3}\.\d{3}\.\d{3})(\d{1,2})$/,
        '$1-$2',
      );
    }

    return resultado;
  }

  return d
    .replace(/^(\d{2})(\d)/, '$1.$2')
    .replace(/^(\d{2})\.(\d{3})(\d)/, '$1.$2.$3')
    .replace(/\.(\d{3})(\d)/, '.$1/$2')
    .replace(/(\d{4})(\d)/, '$1-$2');
}

function telefoneValido() {
  const quantidade = form.value.telefone.replace(/\D/g, '').length;
  return quantidade === 10 || quantidade === 11;
}

function cpfCnpjValido() {
  const d = form.value.cpfCnpj.replace(/\D/g, '');
  return !d || d.length === 11 || d.length === 14;
}

function emailValido() {
  const email = form.value.email.trim();
  return !email || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function nomeValido() {
  return form.value.nome.trim().length > 0;
}

function campoVisivel(campo) {
  return tentouSalvar.value || tocados.value[campo];
}

function formularioValido() {
  return nomeValido() && telefoneValido() && cpfCnpjValido() && emailValido();
}

async function salvarTutor() {
  tentouSalvar.value = true;
  erro.value = '';

  if (!formularioValido()) {
    erro.value = 'Verifique os campos destacados antes de salvar.';
    return;
  }

  salvando.value = true;

  try {
    const dadosTutor = {
      nome: form.value.nome.trim(),
      telefone: form.value.telefone.replace(/\D/g, ''),
      cpf_cnpj: form.value.cpfCnpj.replace(/\D/g, ''),
      email: form.value.email.trim(),
      dataNascimento: form.value.nascimento || null,
      endereco: {
        cep: novoTutor.value.endereco.cep.replace(/\D/g, ''),
        rua: novoTutor.value.endereco.rua,
        numero: novoTutor.value.endereco.numero,
        bairro: novoTutor.value.endereco.bairro,
        cidade: novoTutor.value.endereco.cidade,
        estado: novoTutor.value.endereco.estado,
      },
    };

    const resposta = await fetch(`${API_URL}/tutores`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(dadosTutor),
    });

    const resultado = await resposta.json().catch(() => null);

    if (!resposta.ok) {
      throw new Error(
        resultado?.message ||
          resultado?.erro ||
          'Não foi possível cadastrar o tutor.',
      );
    }

    await router.push('/tutores');
  } catch (e) {
    console.error('Erro ao salvar tutor:', e);
    erro.value = e.message || 'Erro ao conectar com o servidor.';
  } finally {
    salvando.value = false;
  }
}

const novoTutor = ref({
  nome: '',
  cpf_cnpj: '',
  telefone: '',
  email: '',
  dataNascimento: '',
  observacoes: '',
  endereco: {
    rua: '',
    numero: '',
    bairro: '',
    cidade: '',
    estado: '',
    cep: '',
  },
});
const cepApi = ref({});
async function buscaCep(valor) {
  const cep = valor.replace(/\D/g, '');

  if (cep.length !== 8) {
    return;
  }

  try {
    const resposta = await fetch(`https://viacep.com.br/ws/${cep}/json/`);

    if (!resposta.ok) {
      throw new Error('Não foi possível consultar o CEP.');
    }

    const dados = await resposta.json();

    if (dados.erro) {
      throw new Error('CEP não encontrado.');
    }

    cepApi.value = dados;

    novoTutor.value.endereco.rua = dados.logradouro || '';
    novoTutor.value.endereco.bairro = dados.bairro || '';
    novoTutor.value.endereco.cidade = dados.localidade || '';
    novoTutor.value.endereco.estado = dados.uf || '';
  } catch (e) {
    console.error('Erro ao consultar CEP:', e);
    erro.value = e.message || 'Erro ao consultar CEP.';
  }
}
</script>

<template>
  <div>
    <header class="mb-4">
      <h1 class="h2 fw-bold">Cadastrar Tutor</h1>
      <p class="text-secondary">Preencha os dados do tutor.</p>
    </header>

    <RouterLink
      to="/tutores"
      class="btn btn-outline-primary mb-4"
    >
      Voltar para tutores
    </RouterLink>

    <form
      class="row g-3"
      @submit.prevent="salvarTutor"
    >
      <div class="col-md-6">
        <label
          for="nome"
          class="form-label"
        >
          Nome completo *
        </label>
        <input
          id="nome"
          v-model.trim="form.nome"
          @blur="tocados.nome = true"
          type="text"
          class="form-control"
          :class="{
            'is-invalid': campoVisivel('nome') && !nomeValido(),
          }"
          required
        />
        <div
          v-if="campoVisivel('nome') && !nomeValido()"
          class="text-danger small mt-1"
        >
          Ops, campo obrigatório, por favor preencha-o!
        </div>
      </div>

      <div class="col-md-6">
        <label
          for="telefone"
          class="form-label"
        >
          Telefone *
        </label>
        <input
          id="telefone"
          :value="form.telefone"
          @input="form.telefone = formatarTelefone($event.target.value)"
          @blur="tocados.telefone = true"
          type="tel"
          class="form-control"
          :class="{
            'is-invalid': campoVisivel('telefone') && !telefoneValido(),
          }"
          placeholder="(00) 00000-0000"
          maxlength="15"
          required
        />
        <div
          v-if="campoVisivel('telefone') && !telefoneValido()"
          class="text-danger small mt-1"
        >
          {{
            form.telefone.replace(/\D/g, '').length === 0
              ? 'Ops, campo obrigatório, por favor preencha-o!'
              : 'Informe um telefone com DDD e 8 ou 9 dígitos.'
          }}
        </div>
      </div>

      <div class="col-md-6">
        <label
          for="cpfCnpj"
          class="form-label"
        >
          CPF/CNPJ (opcional)
        </label>
        <input
          id="cpfCnpj"
          :value="form.cpfCnpj"
          @input="form.cpfCnpj = formatarCpfCnpj($event.target.value)"
          type="text"
          class="form-control"
          placeholder="000.000.000-00 ou CNPJ"
          maxlength="18"
        />
        <div
          v-if="!cpfCnpjValido()"
          class="text-danger small mt-1"
        >
          Informe 11 dígitos para CPF ou 14 para CNPJ.
        </div>
      </div>

      <div class="col-md-6">
        <label
          for="email"
          class="form-label"
          >E-mail (opcional)</label
        >
        <input
          id="email"
          v-model.trim="form.email"
          type="email"
          class="form-control"
          placeholder="nome@exemplo.com"
        />
        <div
          v-if="!emailValido()"
          class="text-danger small mt-1"
        >
          Informe um e-mail válido.
        </div>
      </div>

      <div class="col-md-6">
        <label
          for="nascimento"
          class="form-label"
        >
          Data de nascimento
        </label>
        <input
          id="nascimento"
          v-model="form.nascimento"
          type="date"
          class="form-control"
        />
      </div>

      <div class="row">
        <div class="col-md-12">
          <h4 class="text-2xl font-bold">Endereço</h4>
        </div>
      </div>

      <!-- CEP do Tutor -->
      <div class="row">
        <div class="col-md-4">
          <label
            for="cep"
            class="form-label"
          >
            CEP
          </label>
          <input
            type="text"
            class="form-control"
            id="cep"
            v-model="novoTutor.endereco.cep"
            required
            @blur="buscaCep(novoTutor.endereco.cep)"
          />
        </div>

        <div class="col-12 col-md-4">
          <!-- RUA -->
          <label
            for="rua"
            class="form-label"
          >
            Rua:
          </label>
          <input
            type="text"
            class="form-control"
            id="rua"
            v-model="novoTutor.endereco.rua"
            required
          />
        </div>
        <!-- Telefone do Tutor -->
        <div class="col-md-4">
          <label
            for="numero"
            class="form-label"
          >
            Número:
          </label>
          <input
            type="text"
            class="form-control"
            id="numero"
            v-model="novoTutor.endereco.numero"
            required
          />
        </div>
      </div>

      <div class="row">
        <div class="col-md-4">
          <label
            for="bairro"
            class="form-label"
          >
            Bairro
          </label>
          <input
            type="text"
            class="form-control"
            id="bairro"
            v-model="novoTutor.endereco.bairro"
            required
          />
        </div>

        <div class="col-12 col-md-4">
          <!-- Cidade -->
          <label
            for="cidade"
            class="form-label"
          >
            Cidade:
          </label>
          <input
            type="text"
            class="form-control"
            id="cidade"
            v-model="novoTutor.endereco.cidade"
            required
          />
        </div>
        <!-- Estado -->
        <div class="col-md-4">
          <label
            for="estado"
            class="form-label"
          >
            Estado:
          </label>
          <input
            type="text"
            class="form-control"
            id="estado"
            v-model="novoTutor.endereco.estado"
            required
          />
        </div>
      </div>

      <div
        v-if="erro"
        class="col-12"
      >
        <div class="alert alert-danger mb-0">{{ erro }}</div>
      </div>

      <div class="col-12 d-flex gap-2 mt-4">
        <button
          type="submit"
          class="btn btn-success"
          :disabled="!formularioValido() || salvando"
        >
          {{ salvando ? 'Salvando...' : 'Salvar Tutor' }}
        </button>

        <RouterLink
          to="/tutores"
          class="btn btn-secondary"
        >
          Cancelar
        </RouterLink>
      </div>
    </form>
  </div>
</template>
